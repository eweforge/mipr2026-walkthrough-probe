"""走查 run 主程式:串接所有元件。

執行流程:
1. Init logger / event_capture / fsm_observer / llm_wizard / llm_interviewer
2. 啟動 task_interface UI
3. UI keystroke callback → event_capture → fsm_observer check
4. 30 秒 window review timer → fsm_observer.on_window_review
5. FSM 進 STRESS_FRUSTRATION → llm_wizard.generate_intervention → UI.show_intervention
6. UI run end callback → 切到訪談模式 → llm_interviewer 跑
"""
import time
import threading
import yaml
from pathlib import Path
from harness.task_interface import TaskInterface
from harness.event_capture import EventCapture
from harness.fsm_observer import FSMObserver, FSMState
from harness.llm_wizard import LLMWizard
from harness.llm_interviewer import LLMInterviewer
from harness.logger import Logger


class WalkthroughRun:
    def __init__(self, run_id: str, persona: str, condition: str,
                 run_dir: Path, config_dir: Path):
        self.run_id = run_id
        self.persona = persona
        self.condition = condition

        # Load puzzle vars
        with open(config_dir / "puzzle_vars_default.yaml", "r", encoding="utf-8") as f:
            self.puzzle_vars = yaml.safe_load(f)

        # Init components
        self.logger = Logger(run_dir=run_dir, run_id=run_id)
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
            frustration_window_minutes=self.puzzle_vars["frustration_repeat_threshold"]["window_minutes"],
            frustration_repeat_count=self.puzzle_vars["frustration_repeat_threshold"]["count"],
        )

        self.wizard = LLMWizard(
            config_dir=config_dir,
            audit_path=run_dir / "llm_wizard_audit.jsonl",
            max_interventions_per_run=self.puzzle_vars["max_interventions_per_run"],
            cooldown_minutes=self.puzzle_vars["intervention_cooldown_minutes"],
        )
        self.config_dir = config_dir
        self.run_dir = run_dir

        # State
        self._window_start_ms = int(time.time() * 1000)
        self._window_keystroke_count = 0
        self._window_content_start_length = 0
        self._content_total_length = 0
        self._intervention_active = False
        self._intervention_active_id: str = ""
        self.previous_interventions: list[str] = []

        # UI(在 run() 時建立)
        self.ui = None
        self._stop_loop = False

    def _on_keystroke(self, ch: str, ts: int):
        self.capture.on_keystroke(ch, ts)
        self._window_keystroke_count += 1
        self._content_total_length += 1

        # 第一個 keystroke → FSM 檢查 hesitation
        if not self.fsm._first_keystroke_done:
            transition = self.fsm.on_first_keystroke(ts)
            if transition:
                transition["timestamp_ms"] = ts
                self.logger.write_event(transition)

        # 介入活躍中:user 反應
        if self._intervention_active:
            transition = self.fsm.on_post_intervention_keystroke(
                intervention_id=self._intervention_active_id,
                timestamp_ms=ts,
                modified_original=True,  # 簡化:有 keystroke 視為 modify
            )
            if transition:
                transition["timestamp_ms"] = ts
                self.logger.write_event(transition)
            self._intervention_active = False

    def _on_modality_switch(self, old: str, new: str, ts: int):
        self.capture.declare_modality_switch(old, new, ts)
        self.logger.write_event({
            "timestamp_ms": ts,
            "event_type": "modality_switch",
            "state": self.fsm.current_state.value,
            "modality": new,
            "duration_ms": 0,
        })

    def _on_reference_open(self, ref_type: str, ts: int):
        self.capture.declare_reference_open(ref_type, ts)
        self.logger.write_event({
            "timestamp_ms": ts,
            "event_type": "ref_open",
            "state": self.fsm.current_state.value,
            "modality": self.ui.current_modality if self.ui else "text",
            "reference_browse_count": self.capture.reference_browse_count,
            "reference_browse_diversity": self.capture.reference_browse_diversity,
            "duration_ms": 0,
        })

    def _on_phase_transition(self, old_phase: int, ts: int):
        new_phase = old_phase + 1
        self.fsm.mark_phase_start(ts)
        self.logger.write_event({
            "timestamp_ms": ts,
            "event_type": "phase_transition",
            "state": self.fsm.current_state.value,
            "duration_ms": 0,
            "trigger_event": f"phase_{old_phase}_to_{new_phase}",
        })

    def _window_review_loop(self):
        """背景 thread:每 30 秒 review window。"""
        while not self._stop_loop:
            time.sleep(30)
            now_ms = int(time.time() * 1000)
            net_growth = self._content_total_length - self._window_content_start_length

            # 5 分鐘 window 滿了就 review
            if now_ms - self._window_start_ms >= 300000:
                transition = self.fsm.on_window_review(
                    window_start_ms=self._window_start_ms,
                    window_end_ms=now_ms,
                    keystroke_count=self._window_keystroke_count,
                    net_content_growth=net_growth,
                )
                if transition:
                    transition["timestamp_ms"] = now_ms
                    self.logger.write_event(transition)

                # Reset window
                self._window_start_ms = now_ms
                self._window_keystroke_count = 0
                self._window_content_start_length = self._content_total_length

            # 從 event_capture 取情緒訊號 → fsm
            for signal_name, triggered in self.capture.emotion_signals.items():
                if triggered:
                    self.fsm.report_emotion_signal(signal_name, now_ms)

            # 檢查 frustration trigger
            frustration_trans = self.fsm.check_frustration_trigger(now_ms)
            if frustration_trans:
                frustration_trans["timestamp_ms"] = now_ms
                self.logger.write_event(frustration_trans)

            # 若進入 STRESS_FRUSTRATION → call wizard
            if (self.fsm.current_state == FSMState.STRESS_FRUSTRATION
                    and not self._intervention_active
                    and self.puzzle_vars["ai_intervention_enabled"]):
                dwell_ms = now_ms - self._window_start_ms
                result = self.wizard.generate_intervention(
                    persona_description=self.persona,
                    fsm_state=self.fsm.current_state.value,
                    dwell_ms=dwell_ms,
                    task_phase=f"phase {1 if self.ui.current_phase == 1 else 2}" if self.ui else "phase 1",
                    user_modality=self.ui.current_modality if self.ui else "text",
                    recent_events="recent keystroke burst",
                    previous_interventions=self.previous_interventions,
                    now_ms=now_ms,
                )
                if result is not None:
                    self.fsm.on_intervention_shown(
                        intervention_id=result["intervention_id"],
                        timestamp_ms=now_ms,
                        intervention_text=result["intervention_text"],
                    )
                    self.logger.write_event({
                        "timestamp_ms": now_ms,
                        "event_type": "intervention",
                        "state": self.fsm.current_state.value,
                        "modality": self.ui.current_modality if self.ui else "text",
                        "intervention_id": result["intervention_id"],
                        "intervention_hint_shown_at_ms": now_ms,
                        "llm_audit_ref": result["audit_ref"],
                        "duration_ms": 0,
                    })
                    self.previous_interventions.append(result["intervention_text"])
                    self._intervention_active = True
                    self._intervention_active_id = result["intervention_id"]
                    if self.ui:
                        self.ui.show_intervention(result["intervention_text"])

    def _on_run_end(self):
        """tkinter callback:只 signal 結束,不在這裡跑訪談(避免 readline re-entry)。"""
        if getattr(self, "_ended", False):
            return
        self._ended = True
        self._stop_loop = True
        self.logger.close()
        # 訪談留到 tkinter mainloop 結束後在 run() 裡執行

    def _run_interview(self):
        """訪談跑在 tkinter mainloop 結束之後,主執行緒。"""
        print(f"\n=== 走查 {self.run_id} 結束。啟動訪談... ===\n")
        interviewer = LLMInterviewer(
            config_dir=self.config_dir,
            audit_path=self.run_dir / "llm_interviewer_audit.jsonl",
            condition=self.condition,
        )
        q = interviewer.get_next_question()
        while q["action"] != "結束":
            print(f"\n[{q['action']}] {q['text']}")
            try:
                answer = input("> ")
            except EOFError:
                print("\n[訪談中斷:EOF]")
                break
            q = interviewer.record_answer_and_decide(answer)
        print("\n=== 訪談結束 ===")

    def run(self):
        self._stop_loop = False
        self._ended = False
        review_thread = threading.Thread(target=self._window_review_loop, daemon=True)
        review_thread.start()

        # Mark phase start
        self.fsm.mark_phase_start(int(time.time() * 1000))

        self.ui = TaskInterface(
            active_persona=self.persona,
            condition=self.condition,
            on_keystroke=self._on_keystroke,
            on_modality_switch=self._on_modality_switch,
            on_reference_open=self._on_reference_open,
            on_phase_transition=self._on_phase_transition,
            on_run_end=self._on_run_end,
        )
        self.ui.run()  # blocks until tkinter mainloop exits

        # tkinter 結束後再跑訪談(避免 readline re-entry)
        if self._ended:
            self._run_interview()
