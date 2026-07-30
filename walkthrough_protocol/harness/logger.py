"""日誌器:同時寫 CSV + JSONL 雙格式。

CSV 用於即時分析(flat 結構),JSONL 用於保留巢狀結構(例如 puzzle_vars dict)。
"""
import csv
import json
from pathlib import Path
from typing import Any


class Logger:
    """Append-only 雙格式日誌器。"""

    CSV_FIELDS = [
        "timestamp_ms", "event_type", "state", "state_from", "state_to",
        "modality", "duration_ms", "trigger_event",
        "intervention_id", "intervention_hint_shown_at_ms",
        "user_response_to_hint", "reference_browse_count",
        "reference_browse_diversity", "subsequent_task_outcome",
        "time_to_recovery_ms", "burst_content_diff",
        "llm_audit_ref", "failure_subtype", "anomalous_transition"
    ]

    def __init__(self, run_dir: Path, run_id: str):
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.run_id = run_id

        self.csv_path = self.run_dir / "walkthrough_log.csv"
        self.jsonl_path = self.run_dir / "walkthrough_log.jsonl"

        # CSV header(只在首次建立時寫)
        write_header = not self.csv_path.exists()
        self._csv_file = open(self.csv_path, "a", encoding="utf-8", newline="")
        self._csv_writer = csv.DictWriter(
            self._csv_file, fieldnames=self.CSV_FIELDS, extrasaction="ignore"
        )
        if write_header:
            self._csv_writer.writeheader()

        self._jsonl_file = open(self.jsonl_path, "a", encoding="utf-8")

    def write_event(self, event: dict[str, Any]) -> None:
        """寫一個 event 到 CSV + JSONL。"""
        # CSV:扁平化(忽略 nested 欄位 via extrasaction="ignore")
        self._csv_writer.writerow(event)
        self._csv_file.flush()

        # JSONL:完整保留(含 nested puzzle_vars 等)
        self._jsonl_file.write(json.dumps(event, ensure_ascii=False) + "\n")
        self._jsonl_file.flush()

    def close(self) -> None:
        self._csv_file.close()
        self._jsonl_file.close()
