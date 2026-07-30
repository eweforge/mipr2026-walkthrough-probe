"""事件擷取層:鍵盤 + 檔案差異 + user declaration。

- 鍵盤:burst 累積、pre_expression_dwell 計算
- 情緒訊號偵測(V2-5b):rapid_retry / large_delete / type_then_cancel
- User declaration:模態切換、reference 開啟
"""
from dataclasses import dataclass, field
from typing import Optional
import Levenshtein


@dataclass
class KeystrokeEvent:
    content_diff: str
    duration_ms: int
    timestamp_ms: int


class EventCapture:
    """事件擷取與情緒訊號偵測。"""

    BURST_GAP_MS = 2000  # 兩個 keystroke 相隔超過此值即視為新 burst

    def __init__(self):
        self._current_burst_chars: list[str] = []
        self._current_burst_start_ms: Optional[int] = None
        self._last_keystroke_ms: Optional[int] = None
        self._phase_start_ms: Optional[int] = None
        self.pre_expression_dwell_ms: Optional[int] = None

        self._session_content_length = 0
        self._segments_history: list[tuple[str, int, str]] = []

        self.modality_switches: list[dict] = []
        self.reference_opens: list[dict] = []

        self.emotion_signals = {
            "rapid_retry": False,
            "large_delete": False,
            "type_then_cancel": False,
        }

        self._type_cancel_events: list[int] = []

        self._thresholds = {
            "large_delete_ratio": 0.8,
            "type_then_cancel_count": 2,
            "type_then_cancel_window_seconds": 60,
            "type_then_cancel_min_chars": 5,
            "rapid_retry_cycles": 3,
            "rapid_retry_window_seconds": 30,
            "rapid_retry_similarity_threshold": 0.3,
        }

    def set_thresholds(self, **kwargs) -> None:
        self._thresholds.update(kwargs)

    @property
    def reference_browse_count(self) -> int:
        return len(self.reference_opens)

    @property
    def reference_browse_diversity(self) -> int:
        return len(set(r["ref_type"] for r in self.reference_opens))

    def mark_phase_start(self, timestamp_ms: int) -> None:
        self._phase_start_ms = timestamp_ms

    def on_keystroke(self, char: str, timestamp_ms: int) -> None:
        if (self._phase_start_ms is not None
                and self.pre_expression_dwell_ms is None):
            self.pre_expression_dwell_ms = timestamp_ms - self._phase_start_ms

        if self._current_burst_start_ms is None:
            self._current_burst_start_ms = timestamp_ms
        self._current_burst_chars.append(char)
        self._last_keystroke_ms = timestamp_ms
        self._session_content_length += 1

    def flush_burst(self, now_ms: int) -> Optional[KeystrokeEvent]:
        if self._current_burst_start_ms is None:
            return None
        if self._last_keystroke_ms is None:
            return None
        if now_ms - self._last_keystroke_ms < self.BURST_GAP_MS:
            return None

        chars = "".join(self._current_burst_chars)
        burst = KeystrokeEvent(
            content_diff=f"+{len(chars)} chars: '{chars}'",
            duration_ms=self._last_keystroke_ms - self._current_burst_start_ms,
            timestamp_ms=self._current_burst_start_ms,
        )

        self._current_burst_chars = []
        self._current_burst_start_ms = None

        return burst

    def on_backspace_burst(self, count: int, timestamp_ms: int) -> None:
        if self._session_content_length == 0:
            return
        ratio = count / self._session_content_length
        if ratio >= self._thresholds["large_delete_ratio"]:
            self.emotion_signals["large_delete"] = True
        self._session_content_length = max(0, self._session_content_length - count)

    def on_undo(self, timestamp_ms: int) -> None:
        # Check if current burst (keystroke since last undo) meets minimum char threshold
        if len(self._current_burst_chars) >= self._thresholds["type_then_cancel_min_chars"]:
            self._type_cancel_events.append(timestamp_ms)

        window_ms = self._thresholds["type_then_cancel_window_seconds"] * 1000
        self._type_cancel_events = [
            t for t in self._type_cancel_events if timestamp_ms - t <= window_ms
        ]

        if len(self._type_cancel_events) >= self._thresholds["type_then_cancel_count"]:
            self.emotion_signals["type_then_cancel"] = True

        self._current_burst_chars = []
        self._current_burst_start_ms = None

    def on_type_segment(self, content: str, timestamp_ms: int) -> None:
        self._segments_history.append((content, timestamp_ms, "type"))
        self._check_rapid_retry(timestamp_ms)

    def on_delete_segment(self, content: str, timestamp_ms: int) -> None:
        self._segments_history.append((content, timestamp_ms, "delete"))

    def _check_rapid_retry(self, now_ms: int) -> None:
        window_ms = self._thresholds["rapid_retry_window_seconds"] * 1000
        similarity_threshold = self._thresholds["rapid_retry_similarity_threshold"]
        required_cycles = self._thresholds["rapid_retry_cycles"]

        recent = [(c, t, a) for c, t, a in self._segments_history if now_ms - t <= window_ms]

        cycles = 0
        i = 0
        while i + 2 < len(recent):
            c1, _, a1 = recent[i]
            c2, _, a2 = recent[i + 1]
            c3, _, a3 = recent[i + 2]
            if a1 == "type" and a2 == "delete" and a3 == "type":
                if c1 == c2:
                    distance = Levenshtein.distance(c1, c3)
                    if distance / max(len(c1), 1) <= similarity_threshold:
                        cycles += 1
                        i += 2
                        continue
            i += 1

        if cycles >= required_cycles:
            self.emotion_signals["rapid_retry"] = True

    def declare_modality_switch(self, from_modality: str, to_modality: str,
                                 timestamp_ms: int) -> None:
        self.modality_switches.append({
            "from": from_modality, "to": to_modality, "timestamp_ms": timestamp_ms
        })

    def declare_reference_open(self, ref_type: str, timestamp_ms: int) -> None:
        self.reference_opens.append({
            "ref_type": ref_type, "timestamp_ms": timestamp_ms
        })
