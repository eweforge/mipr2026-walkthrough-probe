"""走查 session 狀態管理 — UI-agnostic version。

包既有後端 modules(Logger / EventCapture / FSMObserver / LLMWizard),
提供 method-driven API 給 web server 或其他 UI 層呼叫。
"""
import time
import yaml
from pathlib import Path
from typing import Callable, Optional

from harness.event_capture import EventCapture
from harness.fsm_observer import FSMObserver, FSMState
from harness.llm_wizard import LLMWizard
from harness.logger import Logger
from harness.task_prompts import get_task_prompt


class WalkthroughSession:
    """單一走查 session 的狀態 + 邏輯。UI 層只負責 method calls + callback。"""

    def __init__(self,
                 run_id: str,
                 persona: str,
                 condition: str,
                 run_dir: Path,
                 config_dir: Path,
                 intervention_callback: Optional[Callable[[dict], None]] = None,
                 state_change_callback: Optional[Callable[[dict], None]] = None,
                 puzzle_vars_file: str = "puzzle_vars_default.yaml",
                 test_mode: bool = False):
        self.run_id = run_id
        self.persona = persona
        self.condition = condition
        self.run_dir = Path(run_dir)
        self.config_dir = Path(config_dir)
        self.puzzle_vars_file = puzzle_vars_file
        self.test_mode = test_mode
        self.task_prompt = get_task_prompt(test_mode)

        self._intervention_callback = intervention_callback or (lambda x: None)
        self._state_change_callback = state_change_callback or (lambda x: None)

        # Load puzzle vars (production or TEST mode)
        with open(self.config_dir / puzzle_vars_file, "r", encoding="utf-8") as f:
            self.puzzle_vars = yaml.safe_load(f)

        # Init components
        self.logger = Logger(run_dir=self.run_dir, run_id=run_id)
        self.capture = EventCapture()
        self.capture.set_thresholds(
            large_delete_ratio=self.puzzle_vars["large_delete"]["threshold_ratio"],
            type_then_cancel_count=self.puzzle_vars["type_then_cancel"]["count"],
            type_then_cancel_window_seconds=self.puzzle_vars["type_then_cancel"]["window_seconds"],
            type_then_cancel_min_chars=self.puzzle_vars["type_then_cancel"]["min_chars"],
            rapid_retry_cycles=self.puzzle_vars["rapid_retry"]["cycles"],
            rapid_retry_window_seconds=self.puzzle_vars["rapid_retry"]["window_seconds"],
            rapid_retry_similarity_threshold=self.puzzle_vars["rapid_retry"]["similarity_threshold"],
        )

        self.fsm = FSMObserver(
            hesitation_threshold_ms=self.puzzle_vars["hesitation_threshold_ms"],
            no_input_hesitation_ms=int(self.puzzle_vars.get("no_input_hesitation_seconds", 30) * 1000),
            frustration_window_minutes=self.puzzle_vars["frustration_repeat_threshold"]["window_minutes"],
            frustration_repeat_count=self.puzzle_vars["frustration_repeat_threshold"]["count"],
            active_observation_browse_threshold=self.puzzle_vars.get("reference_browse_threshold_count", 2),
            active_observation_dwell_ms=self.puzzle_vars.get("active_observation_dwell_ms", 8000),
            frustration_recovery_consecutive_windows=self.puzzle_vars.get("frustration_recovery_consecutive_windows", 2),
        )

        self.wizard = LLMWizard(
            config_dir=self.config_dir,
            audit_path=self.run_dir / "llm_wizard_audit.jsonl",
            max_interventions_per_run=self.puzzle_vars["max_interventions_per_run"],
            cooldown_minutes=self.puzzle_vars["intervention_cooldown_minutes"],
            task_prompt=self.task_prompt,
        )

        # Session state
        self._session_started_at_ms = int(time.time() * 1000)  # 時間軸基準
        self._window_start_ms = self._session_started_at_ms
        self._window_keystroke_count = 0
        self._window_content_start_length = 0
        self._content_total_length = 0
        self._intervention_active = False
        self._intervention_active_id = ""
        self._intervention_shown_ts: Optional[int] = None
        self.previous_interventions: list[str] = []
        self.current_phase = 1
        self.current_modality = "text"
        self.ended = False
        self.event_count = 0
        self.intervention_count = 0

        # Session tracking(供訪談 session-aware question 生成)
        self.modality_switches: list[dict] = []      # [{from, to, timestamp_ms}]
        self.reference_opens: list[dict] = []        # [{ref_type, timestamp_ms}]
        self.interventions: list[dict] = []          # [{id, text, modality, timestamp_ms}]
        self.stuck_episodes: list[dict] = []         # [{timestamp_ms, subtype, ...}]
        self.phase2_transition_ts: Optional[int] = None
        self.text_content_estimate = ""              # 累積 user 打的文字(legacy,供 fallback)
        self.stroke_count_by_modality: dict[str, int] = {"text": 0, "sketch": 0, "diagram": 0}
        # Sticky notes(text modality 的離散訊號單位)
        self.notes: dict[str, dict] = {}             # id → {id, x, y, text, created_ts, deleted, selected, justification}
        self.phase2_selections: list[str] = []        # 選定 note ids 順序

        # E005 strict tracking:每次開 ref 之前的 dwell + 合格 ref 開啟計數
        self._last_input_ms: Optional[int] = None     # 任一輸入事件(keystroke / note action)
        self._qualifying_ref_opens_total = 0          # 全 session 累積合格 ref 開啟
        self._qualifying_ref_opens_window_start = 0   # window 開始時的累積數,差值 = window 內合格
        # Window modality switch count(供 amusement focus quality 判定)
        self._window_modality_switches_at_start = 0

        # Mark phase 1 start + log session_start event(時間軸基準點)
        self.fsm.mark_phase_start(self._window_start_ms)
        self._phase1_started_at_ms = self._session_started_at_ms
        self._log_event({
            "timestamp_ms": self._session_started_at_ms,
            "event_type": "session_start",
            "state": self.fsm.current_state.value,
            "modality": self.current_modality,
            "duration_ms": 0,
            "trigger_event": "walkthrough_session_init",
            "elapsed_ms_since_session_start": 0,
            "elapsed_ms_since_phase_start": 0,
        })

    # ───────────── Event processing ─────────────

    def process_keystroke(self, ch: str, ts: int) -> None:
        self.capture.on_keystroke(ch, ts)
        self._window_keystroke_count += 1
        self._content_total_length += 1
        self.event_count += 1
        self._last_input_ms = ts  # 供 E005 dwell-before-ref-open 計算
        self.stroke_count_by_modality[self.current_modality] = (
            self.stroke_count_by_modality.get(self.current_modality, 0) + 1
        )
        if self.current_modality == "text" and ch:
            self.text_content_estimate += ch

        # 第一個 keystroke → FSM 檢查 hesitation,並 log E001 engagement(§3.4 Table 3)
        if not self.fsm._first_keystroke_done:
            self._log_event({
                "timestamp_ms": ts,
                "event_type": "E001_engagement",
                "state": self.fsm.current_state.value,
                "modality": self.current_modality,
                "duration_ms": 0,
                "trigger_event": "first_keystroke",
                "burst_content_diff": f"first input char='{ch}'",
            })
            transition = self.fsm.on_first_keystroke(ts)
            self._flush_fsm_transition(transition, ts)

        # 介入活躍中 + 30s 已過 → timeout 視為 ignore
        if self._intervention_active and self._intervention_shown_ts is not None:
            elapsed = ts - self._intervention_shown_ts
            if elapsed > 30000:
                transition = self.fsm.on_intervention_timeout(
                    intervention_id=self._intervention_active_id,
                    timestamp_ms=ts,
                )
                if transition:
                    transition["timestamp_ms"] = ts
                    self._log_event(transition)
                    self._notify_state_change()
                self._intervention_active = False
                self._intervention_shown_ts = None

    def process_modality_switch(self, to_modality: str, ts: int) -> None:
        old = self.current_modality
        self.capture.declare_modality_switch(old, to_modality, ts)
        self.modality_switches.append({"from": old, "to": to_modality, "timestamp_ms": ts})
        self.current_modality = to_modality
        self._log_event({
            "timestamp_ms": ts,
            "event_type": "modality_switch",
            "state": self.fsm.current_state.value,
            "modality": to_modality,
            "duration_ms": 0,
        })
        self.event_count += 1
        self._notify_state_change()

    def process_reference_open(self, ref_type: str, ts: int) -> None:
        self.capture.declare_reference_open(ref_type, ts)
        self.reference_opens.append({"ref_type": ref_type, "timestamp_ms": ts})

        # E005 strict:計算開 ref 前 dwell,超過閾值才算「合格」
        dwell_threshold_ms = self.puzzle_vars.get("active_observation_dwell_ms", 8000)
        ref_baseline_ts = (
            self._last_input_ms
            if self._last_input_ms is not None
            else self._window_start_ms
        )
        dwell_before_open = ts - ref_baseline_ts
        is_qualifying = dwell_before_open > dwell_threshold_ms
        if is_qualifying:
            self._qualifying_ref_opens_total += 1

        self._log_event({
            "timestamp_ms": ts,
            "event_type": "ref_open",
            "state": self.fsm.current_state.value,
            "modality": self.current_modality,
            "reference_browse_count": self.capture.reference_browse_count,
            "reference_browse_diversity": self.capture.reference_browse_diversity,
            "duration_ms": 0,
            "trigger_details": {
                "dwell_before_open_ms": dwell_before_open,
                "dwell_threshold_ms": dwell_threshold_ms,
                "qualifies_for_E005": is_qualifying,
                "qualifying_ref_opens_total": self._qualifying_ref_opens_total,
            },
        })
        self.event_count += 1
        # 注意:不更新 _last_input_ms — 開 ref 本身不算 "input",
        # 否則 user 開 ref → 立刻再開 ref 的第二次 dwell 會被算成 0
        self._notify_state_change()

    def process_phase_transition(self, ts: int) -> None:
        if self.current_phase != 1:
            return
        # 若 FSM 非 BASELINE,先轉回 BASELINE(phase 邊界 cognitive reset)
        # 避免 phase 2 開始時還在 stress / amusement 狀態出現 anomalous transition
        if self.fsm.current_state != FSMState.BASELINE:
            reset_transition = self.fsm.attempt_transition(
                to_state=FSMState.BASELINE,
                trigger_event="phase_boundary_reset",
                trigger_details={"phase_from": 1, "phase_to": 2},
            )
            self._flush_fsm_transition(reset_transition, ts)
        self.current_phase = 2
        self.phase2_transition_ts = ts
        self.fsm.mark_phase_start(ts)
        self._log_event({
            "timestamp_ms": ts,
            "event_type": "phase_transition",
            "state": self.fsm.current_state.value,
            "duration_ms": 0,
            "trigger_event": "phase_1_to_2",
        })
        self.event_count += 1
        self._notify_state_change()

    def process_intervention_response(self, intervention_id: str, response: str, ts: int) -> None:
        """User 明確對介入的反應(accept / ignore / modify)。

        驅動 E007 三分支:
        - accept → E007c (FRUSTRATION → AMUSEMENT_SUCCESS,立即)
        - modify → E007c partial (同上,trigger 不同)
        - ignore → STRESS_REJECTION,下個 window 才分類 E007a/E007b
        """
        transition = self.fsm.on_intervention_response(
            intervention_id=intervention_id,
            response=response,
            timestamp_ms=ts,
        )
        self._flush_fsm_transition(transition, ts)
        # 紀錄 user 反應(供 §3.7 user_response_to_hint 欄位)
        self._log_event({
            "timestamp_ms": ts,
            "event_type": "intervention_response",
            "state": self.fsm.current_state.value,
            "modality": self.current_modality,
            "intervention_id": intervention_id,
            "user_response_to_hint": response,
            "duration_ms": 0,
        })
        self._intervention_active = False
        self._intervention_shown_ts = None
        self.event_count += 1
        self._notify_state_change()

    def process_backspace(self, count: int, ts: int) -> None:
        """Backspace burst event from frontend → EventCapture large_delete 判定。"""
        self.capture.on_backspace_burst(count=count, timestamp_ms=ts)
        self.event_count += 1
        self._log_event({
            "timestamp_ms": ts,
            "event_type": "backspace_burst",
            "state": self.fsm.current_state.value,
            "modality": self.current_modality,
            "duration_ms": 0,
            "burst_content_diff": f"-{count} chars",
        })

    def process_undo(self, ts: int) -> None:
        """Cmd+Z / Ctrl+Z event from frontend → EventCapture type_then_cancel 判定。"""
        self.capture.on_undo(timestamp_ms=ts)
        self.event_count += 1
        self._log_event({
            "timestamp_ms": ts,
            "event_type": "undo",
            "state": self.fsm.current_state.value,
            "modality": self.current_modality,
            "duration_ms": 0,
        })

    # ───────────── Sticky note events ─────────────

    def process_note_create(self, note_id: str, x: float, y: float, ts: int) -> None:
        self.notes[note_id] = {
            "id": note_id, "x": x, "y": y, "text": "",
            "created_ts": ts, "deleted": False,
            "selected": False, "justification": "",
        }
        self.event_count += 1
        self._content_total_length += 1
        self._window_keystroke_count += 1
        self._last_input_ms = ts  # 算作 input,中斷 dwell-before-ref
        # 第一張 note 觸發 FSM hesitation 檢查(類比 first keystroke)+ E001 engagement
        if not self.fsm._first_keystroke_done:
            self._log_event({
                "timestamp_ms": ts,
                "event_type": "E001_engagement",
                "state": self.fsm.current_state.value,
                "modality": self.current_modality,
                "duration_ms": 0,
                "trigger_event": "first_note_create",
                "burst_content_diff": f"first input note_id={note_id}",
            })
            transition = self.fsm.on_first_keystroke(ts)
            self._flush_fsm_transition(transition, ts)
        self._log_event({
            "timestamp_ms": ts, "event_type": "note_create",
            "state": self.fsm.current_state.value, "modality": self.current_modality,
            "duration_ms": 0,
            "burst_content_diff": f"note created id={note_id}",
        })
        self._notify_state_change()

    def process_note_text(self, note_id: str, text: str, ts: int) -> None:
        if note_id in self.notes:
            self.notes[note_id]["text"] = text
        self._last_input_ms = ts
        self._log_event({
            "timestamp_ms": ts, "event_type": "note_text_commit",
            "state": self.fsm.current_state.value, "modality": self.current_modality,
            "duration_ms": 0,
            "burst_content_diff": f"note {note_id} text len={len(text)}",
        })

    def process_note_move(self, note_id: str, x: float, y: float, ts: int) -> None:
        if note_id in self.notes:
            self.notes[note_id]["x"] = x
            self.notes[note_id]["y"] = y
        self._log_event({
            "timestamp_ms": ts, "event_type": "note_move",
            "state": self.fsm.current_state.value, "modality": self.current_modality,
            "duration_ms": 0,
            "burst_content_diff": f"note {note_id} -> ({x:.0f},{y:.0f})",
        })

    def process_note_delete(self, note_id: str, text_length: int, ts: int) -> None:
        if note_id in self.notes:
            self.notes[note_id]["deleted"] = True
        # 大字數刪除算 large delete(touch emotion signal pipeline)
        if text_length > 0:
            self.capture.on_backspace_burst(count=text_length, timestamp_ms=ts)
        self.event_count += 1
        self._log_event({
            "timestamp_ms": ts, "event_type": "note_delete",
            "state": self.fsm.current_state.value, "modality": self.current_modality,
            "duration_ms": 0,
            "burst_content_diff": f"note {note_id} deleted (-{text_length} chars)",
        })
        self._notify_state_change()

    def process_note_select(self, note_id: str, selected: bool, ts: int) -> None:
        if note_id in self.notes:
            self.notes[note_id]["selected"] = selected
        if selected and note_id not in self.phase2_selections:
            self.phase2_selections.append(note_id)
        elif not selected and note_id in self.phase2_selections:
            self.phase2_selections.remove(note_id)
        self.event_count += 1
        self._log_event({
            "timestamp_ms": ts, "event_type": "note_select",
            "state": self.fsm.current_state.value, "modality": self.current_modality,
            "duration_ms": 0,
            "trigger_event": f"phase2_{'select' if selected else 'unselect'}",
            "burst_content_diff": f"note {note_id} selected={selected}",
        })
        self._notify_state_change()

    def process_note_justify(self, note_id: str, text: str, ts: int) -> None:
        if note_id in self.notes:
            self.notes[note_id]["justification"] = text
        self._log_event({
            "timestamp_ms": ts, "event_type": "note_justify_commit",
            "state": self.fsm.current_state.value, "modality": self.current_modality,
            "duration_ms": 0,
            "burst_content_diff": f"note {note_id} justification len={len(text)}",
        })

    def process_viewport_change(self, modality: str, viewport: dict, ts: int) -> None:
        """Canvas pan / zoom 變動,只寫 log 不觸發 FSM(viewport 操作不算 cognitive load)。"""
        self._log_event({
            "timestamp_ms": ts,
            "event_type": "viewport_change",
            "state": self.fsm.current_state.value,
            "modality": modality,
            "duration_ms": 0,
            "burst_content_diff": f"viewport: x={viewport.get('x', 0):.1f} y={viewport.get('y', 0):.1f} scale={viewport.get('scale', 1):.2f}",
        })

    def process_stroke(self, modality: str, stroke_count: int, ts: int) -> None:
        """Sketch / diagram 完成一個 stroke,當作 modality event 計入 FSM 觀察。"""
        self.stroke_count_by_modality[modality] = (
            self.stroke_count_by_modality.get(modality, 0) + 1
        )
        self.event_count += 1
        self._content_total_length += 1
        self._window_keystroke_count += 1  # 算進 window review

        # Stroke 跟 keystroke 一樣觸發 FSM hesitation 檢查(第一個 stroke 即算 first input)
        if not self.fsm._first_keystroke_done:
            transition = self.fsm.on_first_keystroke(ts)
            self._flush_fsm_transition(transition, ts)

        self._log_event({
            "timestamp_ms": ts,
            "event_type": "stroke",
            "state": self.fsm.current_state.value,
            "modality": modality,
            "duration_ms": 0,
            "burst_content_diff": f"stroke #{stroke_count} on {modality}",
        })
        self._notify_state_change()

    def process_window_review_tick(self) -> None:
        """每 30 秒呼叫一次。檢查 STRESS_FAILURE / FRUSTRATION 觸發 + 可能 call Wizard。"""
        if self.ended:
            return
        now_ms = int(time.time() * 1000)
        net_growth = self._content_total_length - self._window_content_start_length

        # Window review interval(production: 5 min / test: 15 sec,讀 puzzle_vars)
        review_interval_ms = int(self.puzzle_vars.get("failure_window_review_seconds", 300) * 1000)
        if now_ms - self._window_start_ms >= review_interval_ms:
            # Window-relative 計數(差值法)
            qualifying_ref_in_window = (
                self._qualifying_ref_opens_total - self._qualifying_ref_opens_window_start
            )
            modality_switches_in_window = (
                len(self.modality_switches) - self._window_modality_switches_at_start
            )
            transitions = self.fsm.on_window_review(
                window_start_ms=self._window_start_ms,
                window_end_ms=now_ms,
                keystroke_count=self._window_keystroke_count,
                net_content_growth=net_growth,
                reference_browse_count=self.capture.reference_browse_count,
                qualifying_ref_browse_count=qualifying_ref_in_window,
                modality_switch_count=modality_switches_in_window,
                long_dwell_observed=False,
            )
            self._flush_fsm_transition(transitions, now_ms)

            # Reset window
            self._window_start_ms = now_ms
            self._window_keystroke_count = 0
            self._window_content_start_length = self._content_total_length
            self._qualifying_ref_opens_window_start = self._qualifying_ref_opens_total
            self._window_modality_switches_at_start = len(self.modality_switches)

        # 從 event_capture 取情緒訊號 → fsm
        for signal_name, triggered in self.capture.emotion_signals.items():
            if triggered:
                self.fsm.report_emotion_signal(signal_name, now_ms)

        # 檢查 frustration trigger
        frustration_trans = self.fsm.check_frustration_trigger(now_ms)
        self._flush_fsm_transition(frustration_trans, now_ms)

        # 介入觸發:任一 STRESS_* state(REJECTION 例外,避免介入後再介入循環)
        # V2-2b 設計:HESITATION 觸發但 secondary、FAILURE mid、FRUSTRATION primary
        # Cooldown + max_per_run 由 LLMWizard 內部把關
        if (self.fsm.current_state in (
                FSMState.STRESS_HESITATION,
                FSMState.STRESS_FAILURE,
                FSMState.STRESS_FRUSTRATION,
            )
                and not self._intervention_active
                and self.puzzle_vars["ai_intervention_enabled"]
                and self.condition == "intervention"):
            self._trigger_intervention(now_ms)

    def _trigger_intervention(self, now_ms: int) -> None:
        dwell_ms = now_ms - self._window_start_ms
        task_phase = f"phase {self.current_phase}"
        # Content-aware:抓 user 目前的 sticky notes 內容,讓 wizard 知道對方寫了什麼
        active_notes = [n for n in self.notes.values() if not n.get("deleted")]
        note_texts = [n["text"].strip() for n in active_notes if n.get("text", "").strip()]
        if note_texts:
            user_content_summary = "已列出:" + "、".join(note_texts)
        elif active_notes:
            user_content_summary = f"已建立 {len(active_notes)} 張便利貼但內容空"
        else:
            user_content_summary = "(尚未列出任何項目)"

        result = self.wizard.generate_intervention(
            persona_description=self.persona,
            fsm_state=self.fsm.current_state.value,
            dwell_ms=dwell_ms,
            task_phase=task_phase,
            user_modality=self.current_modality,
            recent_events=user_content_summary,
            previous_interventions=self.previous_interventions,
            now_ms=now_ms,
            session_elapsed_ms=now_ms - self._session_started_at_ms,
            phase_elapsed_ms=now_ms - self._current_phase_start_ms(),
        )
        if result is None:
            return
        self.fsm.on_intervention_shown(
            intervention_id=result["intervention_id"],
            timestamp_ms=now_ms,
            intervention_text=result["intervention_text"],
        )
        self._log_event({
            "timestamp_ms": now_ms,
            "event_type": "intervention",
            "state": self.fsm.current_state.value,
            "modality": self.current_modality,
            "intervention_id": result["intervention_id"],
            "intervention_hint_shown_at_ms": now_ms,
            # subtle_indicator_visible_ms:UI 提示顯示時間戳(spec §3.7 D.1)
            # 現行系統「subtle indicator」與「intervention hint」為同一視覺事件(完整 card),
            # 兩欄位共用 timestamp;未來 iteration 可加 pre-signal(如角標 dot)區分
            "subtle_indicator_visible_ms": now_ms,
            "llm_audit_ref": result["audit_ref"],
            "duration_ms": 0,
        })
        self.previous_interventions.append(result["intervention_text"])
        self._intervention_active = True
        self._intervention_active_id = result["intervention_id"]
        self._intervention_shown_ts = now_ms
        self.intervention_count += 1
        self.interventions.append({
            "id": result["intervention_id"],
            "text": result["intervention_text"],
            "modality": self.current_modality,
            "timestamp_ms": now_ms,
        })
        # Push to UI
        self._intervention_callback({
            "intervention_id": result["intervention_id"],
            "text": result["intervention_text"],
            "modality": self.current_modality,
            "timestamp_ms": now_ms,
        })

    # ───────────── End / state snapshot ─────────────

    def end_run(self) -> None:
        if self.ended:
            return
        self.ended = True
        end_ts = int(time.time() * 1000)
        # 1. Selection-count 對照 task target → 行為異常事件(不阻塞,只記錄)
        target = self.task_prompt.get("phase2_target_selections")
        actual = len(self.phase2_selections)
        if target is not None and actual != target:
            self._log_event({
                "timestamp_ms": end_ts,
                "event_type": "selection_count_anomaly",
                "state": self.fsm.current_state.value,
                "duration_ms": 0,
                "target_selections": target,
                "actual_selections": actual,
                "delta": actual - target,
                "direction": "under" if actual < target else "over",
                "note": f"task prompt asks {target}, user picked {actual}",
            })
            self.event_count += 1

        # 2. subsequent_task_outcome:對每個 intervention 計 post-intervention outcome
        #    (paper §3.7 D.6 observation column)
        #    分類 heuristic:
        #      success  = intervention 後 ≥3 個 note_text_commit + 完成 phase 2 進入
        #      partial  = ≥1 個 commit 但未進 phase 2
        #      failure  = 0 commit(user 完全沒繼續 produce)
        for interv in self.interventions:
            interv_ts = interv["timestamp_ms"]
            post_commits = sum(
                1 for n in self.notes.values()
                if not n.get("deleted") and n.get("created_ts", 0) > interv_ts
            )
            phase2_reached_after = (
                self.phase2_transition_ts is not None
                and self.phase2_transition_ts > interv_ts
            )
            if post_commits >= 3 and phase2_reached_after:
                outcome = "success"
            elif post_commits >= 1:
                outcome = "partial"
            else:
                outcome = "failure"
            self._log_event({
                "timestamp_ms": end_ts,
                "event_type": "subsequent_task_outcome",
                "state": self.fsm.current_state.value,
                "duration_ms": 0,
                "intervention_id": interv["id"],
                "intervention_ts": interv_ts,
                "post_intervention_note_commits": post_commits,
                "phase2_reached_after_intervention": phase2_reached_after,
                "subsequent_task_outcome": outcome,
            })
            self.event_count += 1

        # 3. FSM 進終結狀態 TIMEOUT_OR_FAIL
        transition = self.fsm.end_session(timestamp_ms=end_ts, reason="user_declared_end")
        self._flush_fsm_transition(transition, end_ts)
        self.logger.close()

    def snapshot_state(self) -> dict:
        return {
            "run_id": self.run_id,
            "persona": self.persona,
            "condition": self.condition,
            "phase": self.current_phase,
            "modality": self.current_modality,
            "fsm_state": self.fsm.current_state.value,
            "event_count": self.event_count,
            "intervention_count": self.intervention_count,
            "reference_browse_count": self.capture.reference_browse_count,
        }

    def end_snapshot(self) -> dict:
        """Detailed snapshot for interviewer use (session-aware question generation)."""
        # n_signals 從 sticky notes 精準計算(text 模態主資料)
        active_notes = [n for n in self.notes.values() if not n["deleted"]]
        n_signals_notes = len(active_notes)
        # Fallback:若沒用 sticky notes(舊 textarea or 純畫圖),用文字估算
        if n_signals_notes == 0:
            signals = [s.strip() for s in self._split_signals(self.text_content_estimate) if s.strip()]
            n_signals = len(signals) if signals else self.stroke_count_by_modality.get("text", 0) // 10
        else:
            n_signals = n_signals_notes
        return {
            "run_id": self.run_id,
            "persona": self.persona,
            "condition": self.condition,
            "n_signals": n_signals,
            "event_count": self.event_count,
            "session_started_at_ms": self._session_started_at_ms,  # 時間軸基準
            "modality_switches": self.modality_switches,
            "reference_opens": self.reference_opens,
            "interventions": self.interventions,
            "stuck_episodes": self.stuck_episodes,
            "phase2_transition_ts": self.phase2_transition_ts,
            "stroke_counts": self.stroke_count_by_modality,
            "notes": active_notes,
            "phase2_selections": [
                self.notes[nid] for nid in self.phase2_selections if nid in self.notes
            ],
        }

    @staticmethod
    def _split_signals(text: str) -> list[str]:
        """粗估:把使用者打的文字依換行 / 中文逗點 / 頓號 / 數字編號分段。"""
        import re
        # 依換行 / 「、」/ 「,」/ 「,」/ 數字+「.」分段
        parts = re.split(r"[\n、,,;;]|^\s*\d+\.\s*|\s+\d+\.\s*", text)
        return parts

    def _notify_state_change(self) -> None:
        self._state_change_callback(self.snapshot_state())

    def _current_phase_start_ms(self) -> int:
        """當前 phase 啟動時間(供 elapsed 計算)。"""
        if self.current_phase == 2 and self.phase2_transition_ts is not None:
            return self.phase2_transition_ts
        return self._phase1_started_at_ms

    def _log_event(self, event: dict) -> None:
        """寫 log event,自動 augment 時間軸欄位(elapsed since session/phase start)。

        建立 baseline 時間軸:任何 event 都能直接看「離 session 啟動多久」「離當前 phase 啟動多久」,
        不必到 paper 寫作時再從 timestamps 計算。
        """
        ts = event.get("timestamp_ms")
        if ts is None:
            ts = int(time.time() * 1000)
            event["timestamp_ms"] = ts
        event.setdefault("elapsed_ms_since_session_start", ts - self._session_started_at_ms)
        event.setdefault("elapsed_ms_since_phase_start", ts - self._current_phase_start_ms())
        self.logger.write_event(event)

    def _flush_fsm_transition(self, transition_or_list, ts: int) -> None:
        """寫 auto-route 中介(若有)再寫主 transition(s),並通知狀態變動。

        Accepts:
            transition_or_list: dict(單一,可空)或 list[dict](window review 多個)
        """
        for route in self.fsm.drain_pending_routes():
            route["timestamp_ms"] = ts
            self._log_event(route)
        items = (transition_or_list if isinstance(transition_or_list, list)
                 else [transition_or_list])
        wrote_any = False
        for t in items:
            if t:
                t["timestamp_ms"] = ts
                self._log_event(t)
                wrote_any = True
        if wrote_any:
            self._notify_state_change()
