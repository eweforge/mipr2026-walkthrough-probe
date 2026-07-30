"""FSM 狀態觀察器:依 V2-5a 規則從事件流推導狀態轉移。

8 個狀態:
- BASELINE / AMUSEMENT_SUCCESS / ACTIVE_OBSERVATION / TIMEOUT_OR_FAIL
- STRESS_HESITATION / STRESS_FAILURE / STRESS_FRUSTRATION / STRESS_REJECTION

14 個合法 transitions(對應 paper §3.5);終結 transitions(任意 → TIMEOUT_OR_FAIL)
另行允許。

Transition 觸發點:
- on_first_keystroke         → HESITATION entry
- on_window_review           → FAILURE entry / HESITATION+FAILURE recovery /
                                ACTIVE_OBSERVATION entry+recovery /
                                AMUSEMENT_SUCCESS direct entry / REJECTION classification
- check_frustration_trigger  → FRUSTRATION entry
- on_intervention_response   → E007 三分支(REJECTION / AMUSEMENT_SUCCESS)
- end_session                → TIMEOUT_OR_FAIL terminal
"""
from enum import Enum
from typing import Optional


class FSMState(str, Enum):
    BASELINE = "BASELINE"
    AMUSEMENT_SUCCESS = "AMUSEMENT_SUCCESS"
    ACTIVE_OBSERVATION = "ACTIVE_OBSERVATION"
    STRESS_HESITATION = "STRESS_HESITATION"
    STRESS_FAILURE = "STRESS_FAILURE"
    STRESS_FRUSTRATION = "STRESS_FRUSTRATION"
    STRESS_REJECTION = "STRESS_REJECTION"
    TIMEOUT_OR_FAIL = "TIMEOUT_OR_FAIL"


# 15 條 transitions(原 paper §3.5 規範 14 條 + 走查實作期間發現 1 條:
# (STRESS_FRUSTRATION, BASELINE) 嚴格條件 recovery,避免 wizard cooldown/max
# 導致 user 卡死 FRUSTRATION)
ALLOWED_TRANSITIONS: set[tuple[FSMState, FSMState]] = {
    (FSMState.BASELINE, FSMState.STRESS_HESITATION),
    (FSMState.STRESS_HESITATION, FSMState.BASELINE),
    (FSMState.STRESS_HESITATION, FSMState.STRESS_FAILURE),
    (FSMState.BASELINE, FSMState.STRESS_FAILURE),
    (FSMState.STRESS_FAILURE, FSMState.BASELINE),
    (FSMState.STRESS_FAILURE, FSMState.STRESS_FRUSTRATION),
    (FSMState.STRESS_FRUSTRATION, FSMState.STRESS_REJECTION),
    (FSMState.STRESS_FRUSTRATION, FSMState.AMUSEMENT_SUCCESS),
    (FSMState.STRESS_FRUSTRATION, FSMState.BASELINE),  # 第 15 條:strict recovery
    (FSMState.STRESS_REJECTION, FSMState.BASELINE),
    (FSMState.STRESS_REJECTION, FSMState.STRESS_FAILURE),
    (FSMState.BASELINE, FSMState.ACTIVE_OBSERVATION),
    (FSMState.ACTIVE_OBSERVATION, FSMState.BASELINE),
    (FSMState.BASELINE, FSMState.AMUSEMENT_SUCCESS),
    (FSMState.AMUSEMENT_SUCCESS, FSMState.BASELINE),
}

# Terminal transitions(任意活躍狀態 → TIMEOUT_OR_FAIL,結束 session 用)
# 不在 14 條 canonical 內,但合法(獨立記)
TERMINAL_TRANSITIONS: set[tuple[FSMState, FSMState]] = {
    (s, FSMState.TIMEOUT_OR_FAIL)
    for s in FSMState
    if s != FSMState.TIMEOUT_OR_FAIL
}


# AMUSEMENT_SUCCESS 直接進入門檻:連續 N 個 window 都流暢輸入(無 STRESS_* 觸發)
AMUSEMENT_FLUENT_WINDOWS_THRESHOLD = 3


class FSMObserver:
    def __init__(self,
                 hesitation_threshold_ms: int = 3000,
                 no_input_hesitation_ms: int = 30000,
                 frustration_window_minutes: int = 5,
                 frustration_repeat_count: int = 2,
                 active_observation_browse_threshold: int = 2,
                 active_observation_dwell_ms: int = 8000,
                 frustration_recovery_consecutive_windows: int = 2,
                 amusement_fluent_windows: int = AMUSEMENT_FLUENT_WINDOWS_THRESHOLD):
        self.current_state = FSMState.BASELINE
        self.hesitation_threshold_ms = hesitation_threshold_ms
        self.no_input_hesitation_ms = no_input_hesitation_ms
        self.frustration_window_ms = frustration_window_minutes * 60 * 1000
        self.frustration_repeat_count = frustration_repeat_count
        self.active_observation_browse_threshold = active_observation_browse_threshold
        self.active_observation_dwell_ms = active_observation_dwell_ms
        self.frustration_recovery_consecutive_windows = frustration_recovery_consecutive_windows
        self.amusement_fluent_windows_required = amusement_fluent_windows

        self._phase_start_ms: Optional[int] = None
        self._first_keystroke_done = False
        self._failure_entries: list[int] = []
        # time_to_recovery_ms 追蹤(paper §3.7 D.7):紀錄當前 stress 段落起點
        self._stress_entry_ms: Optional[int] = None
        self._emotion_signals: dict[str, int] = {}

        self.failure_subtype: Optional[str] = None
        self._active_interventions: dict[str, dict] = {}
        self._pending_routes: list[dict] = []
        # FRUSTRATION strict recovery 用:連續 fluent + 無 stress 訊號 window 計數
        self._frustration_recovery_streak = 0
        # AMUSEMENT focus quality 追蹤(在 on_window_review 中決定)
        self._last_amusement_focus_quality: Optional[str] = None
        # E007 三分支用:REJECTION 進入後等待 next window 觀察分類
        self._rejection_pending_since: Optional[int] = None
        # AMUSEMENT_SUCCESS direct entry:連續流暢 window 計數
        self._consecutive_fluent_windows = 0
        # 防多重 fire AMUSEMENT_SUCCESS
        self._ever_entered_amusement = False

    def mark_phase_start(self, timestamp_ms: int) -> None:
        self._phase_start_ms = timestamp_ms
        self._first_keystroke_done = False

    # ───────────── Entry triggers ─────────────

    def on_first_keystroke(self, timestamp_ms: int) -> dict:
        if self._first_keystroke_done or self._phase_start_ms is None:
            return {}
        self._first_keystroke_done = True
        dwell = timestamp_ms - self._phase_start_ms
        if dwell > self.hesitation_threshold_ms:
            return self.attempt_transition(
                to_state=FSMState.STRESS_HESITATION,
                trigger_event="E002_pre_expression_dwell_exceeded",
                trigger_details={"pre_expression_dwell_ms": dwell},
            )
        return {}

    def on_window_review(self,
                         window_start_ms: int,
                         window_end_ms: int,
                         keystroke_count: int,
                         net_content_growth: int,
                         reference_browse_count: int = 0,
                         qualifying_ref_browse_count: int = 0,
                         modality_switch_count: int = 0,
                         long_dwell_observed: bool = False) -> list[dict]:
        """Window review.可能 emit 多個 transition。

        Args:
            reference_browse_count: 累積 reference 開啟次數(總)
            qualifying_ref_browse_count: 累積「合格」ref 開啟次數
                (每次開 ref 前 dwell > active_observation_dwell_ms 才算合格)
                E005 strict 觸發用此 count
            modality_switch_count: 此 window 內 modality 切換次數(供 focus quality 判定)
            long_dwell_observed: 此 window 內是否有長時間 dwell

        Returns: 觸發的 transitions list(可能空、可能 1+ 個)。
        """
        transitions = []
        fluent = keystroke_count > 0 and net_content_growth >= 10

        # 此 window 內是否有新 failure_entry / emotion_signal(供 FRUSTRATION strict recovery 判定)
        new_failure_in_window = any(
            window_start_ms <= t <= window_end_ms for t in self._failure_entries
        )
        new_emotion_in_window = any(
            window_start_ms <= t <= window_end_ms for t in self._emotion_signals.values()
        )

        # ─── 0b. NO-INPUT HESITATION(E002 修正版,user 從未輸入但已坐了很久)
        # Spec §3.4 Table 3 E002 是「表達前 dwell 過長」— 若 user 永遠不打字,
        # 原本 on_first_keystroke 永不觸發,等同 E002 永不觀察到。
        # 此處補:BASELINE + 從未 first keystroke + phase_start 距今 > no_input_hesitation_ms
        # → 主動觸發 STRESS_HESITATION,標 _first_keystroke_done=True 避免之後重發
        if (self.current_state == FSMState.BASELINE
                and not self._first_keystroke_done
                and self._phase_start_ms is not None
                and (window_end_ms - self._phase_start_ms) > self.no_input_hesitation_ms):
            self._first_keystroke_done = True  # 阻止之後 on_first_keystroke 重發
            t = self.attempt_transition(
                to_state=FSMState.STRESS_HESITATION,
                trigger_event="E002_no_input_dwell_exceeded",
                trigger_details={
                    "dwell_ms_since_phase_start": window_end_ms - self._phase_start_ms,
                    "threshold_ms": self.no_input_hesitation_ms,
                    "note": "user has not provided any input since phase start",
                },
            )
            if t:
                transitions.append(t)
            return transitions

        # ─── 0a. STRESS_FRUSTRATION strict recovery(第 15 條 transition)
        # 條件:fluent + 此 window 內無新 failure entry + 無新 emotion signal
        # 連續達標 N 個 window → BASELINE
        if self.current_state == FSMState.STRESS_FRUSTRATION:
            calm = fluent and not new_failure_in_window and not new_emotion_in_window
            if calm:
                self._frustration_recovery_streak += 1
                if self._frustration_recovery_streak >= self.frustration_recovery_consecutive_windows:
                    self._frustration_recovery_streak = 0
                    t = self.attempt_transition(
                        to_state=FSMState.BASELINE,
                        trigger_event="frustration_strict_recovery",
                        trigger_details={
                            "consecutive_calm_windows": self.frustration_recovery_consecutive_windows,
                            "window_keystroke_count": keystroke_count,
                            "window_net_growth": net_content_growth,
                            "note": "15th transition extension — sustained calm without stress signals",
                        },
                    )
                    if t:
                        transitions.append(t)
                    return transitions
            else:
                # 中斷 streak
                self._frustration_recovery_streak = 0

        # ─── 0. REJECTION post-window classification(E007a vs E007b)─────
        if self.current_state == FSMState.STRESS_REJECTION:
            # 判斷 task_continued(fluent input) vs subsequent_failure(stuck)
            if fluent:
                # E007a 拒絕後復原
                self._rejection_pending_since = None
                t = self.attempt_transition(
                    to_state=FSMState.BASELINE,
                    trigger_event="E007a_rejection_recover",
                    trigger_details={
                        "window_keystroke_count": keystroke_count,
                        "window_net_growth": net_content_growth,
                    },
                )
                if t:
                    transitions.append(t)
            elif keystroke_count > 0 and net_content_growth < 10:
                # E007b 拒絕後惡化:stuck pattern
                self._rejection_pending_since = None
                t = self.attempt_transition(
                    to_state=FSMState.STRESS_FAILURE,
                    trigger_event="E007b_rejection_degrade",
                    trigger_details={
                        "window_keystroke_count": keystroke_count,
                        "window_net_growth": net_content_growth,
                    },
                )
                if t:
                    transitions.append(t)
            # 若 window 都沒輸入 → 繼續在 REJECTION 等下個 window
            return transitions

        # ─── 1. STRESS_HESITATION / STRESS_FAILURE recovery ──────────
        recoverable_states = (FSMState.STRESS_HESITATION, FSMState.STRESS_FAILURE)
        if fluent and self.current_state in recoverable_states:
            t = self.attempt_transition(
                to_state=FSMState.BASELINE,
                trigger_event="fluent_input_recovery",
                trigger_details={
                    "window_start_ms": window_start_ms,
                    "window_end_ms": window_end_ms,
                    "keystroke_count": keystroke_count,
                    "net_content_growth": net_content_growth,
                    "from_state": self.current_state.value,
                },
            )
            if t:
                transitions.append(t)
            # recovery 之後重新評估 fluent windows 計數(這 window 算 fluent 一次)
            self._consecutive_fluent_windows = 1
            return transitions

        # ─── 2. ACTIVE_OBSERVATION entry(E005,strict version)─────
        # 條件(per spec §3.4 Table 3 strict 解讀):
        # 在 BASELINE + qualifying ref browses ≥ threshold + 無大量輸入
        # 「qualifying」= 每次開 ref 前 dwell > active_observation_dwell_ms(預設 8000)
        # 這比 raw ref_count 嚴格,避免「快速點開多個 ref」誤判為深度觀察
        if (self.current_state == FSMState.BASELINE
                and qualifying_ref_browse_count >= self.active_observation_browse_threshold
                and keystroke_count < 5):
            self._consecutive_fluent_windows = 0
            t = self.attempt_transition(
                to_state=FSMState.ACTIVE_OBSERVATION,
                trigger_event="E005_active_observation",
                trigger_details={
                    "qualifying_ref_browse_count": qualifying_ref_browse_count,
                    "total_ref_browse_count": reference_browse_count,
                    "dwell_threshold_ms": self.active_observation_dwell_ms,
                    "long_dwell_observed": long_dwell_observed,
                    "window_keystroke_count": keystroke_count,
                },
            )
            if t:
                transitions.append(t)
            return transitions

        # ─── 3. STRESS_FAILURE entry(stuck-episode)─────────────
        if keystroke_count > 0 and net_content_growth < 10:
            self._consecutive_fluent_windows = 0
            if keystroke_count > 50 and net_content_growth < 10:
                self.failure_subtype = "revision_heavy"
            elif keystroke_count < 5 and net_content_growth < 5:
                self.failure_subtype = "stagnation"
            else:
                self.failure_subtype = "mixed"
            t = self.attempt_transition(
                to_state=FSMState.STRESS_FAILURE,
                trigger_event="E003_stuck_episode",
                trigger_details={
                    "window_start_ms": window_start_ms,
                    "window_end_ms": window_end_ms,
                    "keystroke_count": keystroke_count,
                    "net_content_growth": net_content_growth,
                    "failure_subtype": self.failure_subtype,
                },
            )
            if t:
                transitions.append(t)
            return transitions

        # ─── 4. ACTIVE_OBSERVATION recovery(開始有效輸入)───────
        if self.current_state == FSMState.ACTIVE_OBSERVATION and keystroke_count >= 5:
            t = self.attempt_transition(
                to_state=FSMState.BASELINE,
                trigger_event="active_observation_recovery",
                trigger_details={"window_keystroke_count": keystroke_count},
            )
            if t:
                transitions.append(t)
            # fall through 繼續評估 fluent windows 計數

        # ─── 5. AMUSEMENT_SUCCESS direct entry ────────────────
        # 連續 N 個 window 流暢輸入(無 STRESS_* 觸發)→ AMUSEMENT_SUCCESS
        # 順便判定 focus quality(deep / loose):
        #   deep   = window 內無 modality switch + 無 emotion signal
        #   loose  = 有 modality switch 或有 emotion signal
        if fluent:
            self._consecutive_fluent_windows += 1
            if (self.current_state == FSMState.BASELINE
                    and self._consecutive_fluent_windows >= self.amusement_fluent_windows_required):
                self._ever_entered_amusement = True
                focus_quality = (
                    "deep"
                    if (modality_switch_count == 0 and not new_emotion_in_window)
                    else "loose"
                )
                self._last_amusement_focus_quality = focus_quality
                t = self.attempt_transition(
                    to_state=FSMState.AMUSEMENT_SUCCESS,
                    trigger_event=f"sustained_fluent_success_{focus_quality}",
                    trigger_details={
                        "consecutive_fluent_windows": self._consecutive_fluent_windows,
                        "focus_quality": focus_quality,
                        "modality_switch_count_in_window": modality_switch_count,
                        "emotion_signal_in_window": new_emotion_in_window,
                    },
                )
                if t:
                    transitions.append(t)
                return transitions
        else:
            self._consecutive_fluent_windows = 0

        # ─── 6. AMUSEMENT_SUCCESS recovery(activity drop / new stress)───
        # 若已在 AMUSEMENT_SUCCESS 但本 window 不 fluent → 回 BASELINE
        if (self.current_state == FSMState.AMUSEMENT_SUCCESS
                and not fluent and keystroke_count == 0):
            t = self.attempt_transition(
                to_state=FSMState.BASELINE,
                trigger_event="amusement_activity_drop",
                trigger_details={"window_keystroke_count": keystroke_count},
            )
            if t:
                transitions.append(t)

        return transitions

    # ───────────── Frustration ─────────────

    def record_failure_entry(self, timestamp_ms: int) -> None:
        self._failure_entries.append(timestamp_ms)

    def report_emotion_signal(self, signal_name: str, timestamp_ms: int) -> None:
        self._emotion_signals[signal_name] = timestamp_ms

    def check_frustration_trigger(self, now_ms: int) -> dict:
        recent_failures = [
            t for t in self._failure_entries
            if now_ms - t <= self.frustration_window_ms
        ]
        if len(recent_failures) < self.frustration_repeat_count:
            return {}
        recent_emotions = [
            s for s, t in self._emotion_signals.items()
            if now_ms - t <= self.frustration_window_ms
        ]
        if len(recent_emotions) < 1:
            return {}
        return self.attempt_transition(
            to_state=FSMState.STRESS_FRUSTRATION,
            trigger_event="E004_frustration",
            trigger_details={
                "failure_count_in_window": len(recent_failures),
                "emotion_signals": recent_emotions,
            },
        )

    # ───────────── E007 三分支 intervention response ─────────────

    def on_intervention_shown(self, intervention_id: str,
                              timestamp_ms: int,
                              intervention_text: str) -> None:
        self._active_interventions[intervention_id] = {
            "shown_at_ms": timestamp_ms,
            "text": intervention_text,
            "responded": False,
            "response_kind": None,
        }

    def on_intervention_response(self, intervention_id: str,
                                  response: str,
                                  timestamp_ms: int) -> dict:
        """User 對介入的明確反應。response 必為 'accept' / 'ignore' / 'modify' 之一。

        - accept: E007c 接受後轉化 → FRUSTRATION → AMUSEMENT_SUCCESS(立即)
        - ignore: 進 STRESS_REJECTION,下個 window review 才分類 E007a / E007b
        - modify: 視為部分接受(同 accept 路徑,但 trigger_event 不同)
        """
        if intervention_id not in self._active_interventions:
            return {}
        intervention = self._active_interventions[intervention_id]
        elapsed = timestamp_ms - intervention["shown_at_ms"]
        if intervention["responded"]:
            return {}
        intervention["responded"] = True
        intervention["response_kind"] = response
        intervention["response_latency_ms"] = elapsed

        if response == "accept":
            return self.attempt_transition(
                to_state=FSMState.AMUSEMENT_SUCCESS,
                trigger_event="E007c_acceptance_transformation",
                trigger_details={
                    "intervention_id": intervention_id,
                    "response": response,
                    "response_latency_ms": elapsed,
                },
            )
        elif response == "modify":
            # 視為部分 accept → AMUSEMENT_SUCCESS,trigger 區分
            return self.attempt_transition(
                to_state=FSMState.AMUSEMENT_SUCCESS,
                trigger_event="E007c_modify_partial_acceptance",
                trigger_details={
                    "intervention_id": intervention_id,
                    "response": response,
                    "response_latency_ms": elapsed,
                },
            )
        elif response == "ignore":
            self._rejection_pending_since = timestamp_ms
            return self.attempt_transition(
                to_state=FSMState.STRESS_REJECTION,
                trigger_event="E007_rejection_pending_classification",
                trigger_details={
                    "intervention_id": intervention_id,
                    "response": response,
                    "response_latency_ms": elapsed,
                },
            )
        else:
            return {}

    def on_intervention_timeout(self, intervention_id: str, timestamp_ms: int) -> dict:
        """介入顯示 30 秒內 user 無回應 → 視為 ignore。"""
        if intervention_id not in self._active_interventions:
            return {}
        intervention = self._active_interventions[intervention_id]
        if intervention["responded"]:
            return {}
        return self.on_intervention_response(intervention_id, "ignore", timestamp_ms)

    # ───────────── Terminal ─────────────

    def end_session(self, timestamp_ms: int, reason: str = "user_declared_end") -> dict:
        """Session 結束:進 TIMEOUT_OR_FAIL terminal state。"""
        if self.current_state == FSMState.TIMEOUT_OR_FAIL:
            return {}
        return self.attempt_transition(
            to_state=FSMState.TIMEOUT_OR_FAIL,
            trigger_event=f"session_end_{reason}",
            trigger_details={"reason": reason, "timestamp_ms": timestamp_ms},
        )

    # ───────────── Core transition ─────────────

    def attempt_transition(self,
                           to_state: FSMState,
                           trigger_event: str,
                           trigger_details: Optional[dict] = None,
                           timestamp_ms: Optional[int] = None) -> dict:
        """嘗試轉移到 to_state。同 state 不發 event。

        若不在 ALLOWED_TRANSITIONS 也不在 TERMINAL_TRANSITIONS,
        但可經 BASELINE 中介(from → BASELINE 與 BASELINE → to 都合法),
        則自動 emit 中介 transition 後再到 to_state。
        中介 transitions 透過 self._pending_routes append,呼叫端讀取。

        timestamp_ms:用於追蹤 stress → BASELINE 之 time_to_recovery_ms
                     (paper §3.7 D.7 observation column)。可從 trigger_details
                     的 window_end_ms 推斷,或由呼叫端明示。

        Returns: 主要 transition dict(可能空)。
        """
        from_state = self.current_state

        # 嘗試從 trigger_details 推斷 ts(若 caller 沒明示)
        if timestamp_ms is None and trigger_details:
            timestamp_ms = trigger_details.get("window_end_ms") or trigger_details.get("timestamp_ms")

        # Side effects must happen even on self-loop(供 frustration 統計用)
        if to_state == FSMState.STRESS_FAILURE:
            self.record_failure_entry(
                trigger_details.get("window_end_ms", 0) if trigger_details else 0
            )

        # Self-loop guard
        if from_state == to_state:
            return {}

        is_canonical = (from_state, to_state) in ALLOWED_TRANSITIONS
        is_terminal = (from_state, to_state) in TERMINAL_TRANSITIONS
        is_allowed = is_canonical or is_terminal

        # P0 #4 fix: auto-route through BASELINE 若直接 transition 不合法
        # 但 (from, BASELINE) 跟 (BASELINE, to) 都合法
        if (not is_allowed
                and from_state != FSMState.BASELINE
                and to_state != FSMState.BASELINE
                and (from_state, FSMState.BASELINE) in ALLOWED_TRANSITIONS
                and (FSMState.BASELINE, to_state) in ALLOWED_TRANSITIONS):
            # Emit intermediate transition first
            intermediate = {
                "event_type": "fsm_transition",
                "state_from": from_state.value,
                "state_to": FSMState.BASELINE.value,
                "trigger_event": f"auto_route_via_baseline_for_{trigger_event}",
                "trigger_details": {
                    "auto_routed": True,
                    "ultimate_target": to_state.value,
                    "original_trigger": trigger_event,
                },
                "anomalous_transition": False,
                "is_terminal": False,
            }
            self._pending_routes.append(intermediate)
            self.current_state = FSMState.BASELINE
            from_state = FSMState.BASELINE
            is_allowed = True  # 第二段 (BASELINE, to) 是 canonical

        # time_to_recovery_ms 計算(paper §3.7 D.7):
        # 進入 STRESS_* → 設 entry_ms;從 STRESS_* 回 BASELINE → 計算 elapsed
        STRESS_STATES = {
            FSMState.STRESS_HESITATION, FSMState.STRESS_FAILURE,
            FSMState.STRESS_FRUSTRATION, FSMState.STRESS_REJECTION,
        }
        time_to_recovery_ms = None
        if from_state in STRESS_STATES and to_state == FSMState.BASELINE:
            if self._stress_entry_ms is not None and timestamp_ms is not None:
                time_to_recovery_ms = timestamp_ms - self._stress_entry_ms
            self._stress_entry_ms = None
        elif from_state not in STRESS_STATES and to_state in STRESS_STATES:
            self._stress_entry_ms = timestamp_ms

        td = dict(trigger_details or {})
        if time_to_recovery_ms is not None:
            td["time_to_recovery_ms"] = time_to_recovery_ms

        transition = {
            "event_type": "fsm_transition",
            "state_from": from_state.value,
            "state_to": to_state.value,
            "trigger_event": trigger_event,
            "trigger_details": td,
            "anomalous_transition": not is_allowed,
            "is_terminal": is_terminal,
        }
        # 同時把 time_to_recovery_ms 提到 top-level,便於 verify_rq2 探到 column
        if time_to_recovery_ms is not None:
            transition["time_to_recovery_ms"] = time_to_recovery_ms

        self.current_state = to_state
        return transition

    def drain_pending_routes(self) -> list[dict]:
        """讀取並清空 auto-route 中介 transitions(呼叫端先 write 中介、再 write 主 transition)。"""
        routes = self._pending_routes
        self._pending_routes = []
        return routes
