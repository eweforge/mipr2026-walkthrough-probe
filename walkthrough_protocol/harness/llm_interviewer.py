"""LLM Interviewer:訪談主持系統。

職責:
1. Load question_bank.json
2. 依 session snapshot 過濾 conditional 題目
3. 把問題文字裡的占位符替換成實際 session 資料({n_signals} / {timestamp_X} / {intervention_id} 等)
4. 依序派發 main question(逐字)
5. 接收 user 答案 → call LLM 判定 vague → dispatch probe 或下一題
6. Probe text 是 "[VAGUE_ANSWER]" / "[NO_PROBE_*]" → 不輸出,直接 mark vague 跳下一題
7. Probe 2 仍 vague → mark [VAGUE_ANSWER] 進下一題
8. 全程寫 chat audit
"""
import json
import re
import yaml
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
import requests


SKIP_MARKERS = ("[VAGUE_ANSWER]", "[NO_PROBE_1]", "[NO_PROBE_2]", "")


def _format_ts(ts_ms: Optional[int]) -> str:
    if ts_ms is None:
        return "(無)"
    return datetime.fromtimestamp(ts_ms / 1000).strftime("%H:%M:%S")


def _format_elapsed(ts_ms: Optional[int], session_start_ms: Optional[int]) -> str:
    """把絕對 ts 換成相對 session start 的友善描述。
    > cognitive recall 對「task 開始 N 分鐘時」比 wall-clock 自然得多。
    """
    if ts_ms is None or session_start_ms is None:
        return "(無)"
    delta_s = max(0, (ts_ms - session_start_ms) // 1000)
    minutes = delta_s // 60
    seconds = delta_s % 60
    if minutes == 0:
        return f"任務開始約 {seconds} 秒時"
    if seconds < 15:
        return f"任務開始約 {minutes} 分鐘時"
    return f"任務開始約 {minutes} 分 {seconds} 秒時"


# UI label mapping(對齊 frontend 使用者看到的中文)
MODALITY_LABEL = {"text": "文字", "sketch": "草圖", "diagram": "圖表"}
REFERENCE_LABEL = {"text_doc": "文獻摘要", "image": "圖像參考"}


def _safe_eval_condition(cond: str, namespace: dict) -> bool:
    """Safely evaluate condition string against namespace. Defaults to True on error."""
    if not cond:
        return True
    try:
        # Only allow safe builtins
        return bool(eval(cond, {"__builtins__": {}}, namespace))
    except Exception:
        return True


class LLMInterviewer:
    OLLAMA_URL = "http://localhost:11434/api/generate"

    def __init__(self,
                 config_dir: Path,
                 audit_path: Path,
                 condition: str,
                 session_snapshot: Optional[dict] = None):
        self.config_dir = Path(config_dir)
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)

        self.system_prompt = (self.config_dir / "interviewer_system_prompt.md").read_text(encoding="utf-8")
        with open(self.config_dir / "reproducibility_lock.yaml", "r", encoding="utf-8") as f:
            self.repro_config = yaml.safe_load(f)

        with open(self.config_dir / "question_bank.json", "r", encoding="utf-8") as f:
            self.qbank = json.load(f)

        # Snapshot for placeholder substitution + condition evaluation
        self.snapshot = session_snapshot or {}
        self.placeholders = self._build_placeholders(self.snapshot)
        cond_namespace = self._build_condition_namespace(self.snapshot)

        # 依 condition + session snapshot 組合 + 過濾題目
        raw_questions = list(self.qbank["baseline"])
        if condition == "intervention":
            raw_questions.extend(self.qbank["intervention_additional"])

        # 過濾掉 condition 不符合的題目
        filtered = []
        for q in raw_questions:
            cond_str = q.get("condition", "")
            if _safe_eval_condition(cond_str, cond_namespace):
                # 替換 main + probe 文字中的占位符
                q_processed = {**q}
                for key in ("main", "probe_1", "probe_2"):
                    if key in q_processed and isinstance(q_processed[key], str):
                        q_processed[key] = self._substitute(q_processed[key])
                filtered.append(q_processed)

        self.questions = {q["id"]: q for q in filtered}
        self.question_order = [q["id"] for q in filtered]

        # State
        self.current_qid_idx = 0
        self.current_probe_level = 0
        self.vague_count_current_q = 0

        # Audit metadata
        self._write_audit({
            "role": "system",
            "marker": "interview_init",
            "filtered_question_ids": self.question_order,
            "snapshot_keys": list(self.snapshot.keys()),
        })

    # ───────────── Snapshot → placeholders / condition vars ─────────────

    def _build_placeholders(self, snap: dict) -> dict[str, str]:
        modality_switches = snap.get("modality_switches", [])
        reference_opens = snap.get("reference_opens", [])
        interventions = snap.get("interventions", [])
        stuck_episodes = snap.get("stuck_episodes", [])
        notes = snap.get("notes", [])
        phase2_picks = snap.get("phase2_selections", [])

        # Phase 1 列出的訊號(text 模態 sticky notes 內容)
        note_texts = [n.get("text", "").strip() for n in notes if n.get("text", "").strip()]
        if note_texts:
            notes_summary = "、".join(note_texts)
        else:
            notes_summary = "(無文字內容,可能用 sketch / diagram 模態)"

        # Phase 2 挑選的訊號(按挑選順序)
        pick_texts = [p.get("text", "").strip() for p in phase2_picks if p.get("text", "").strip()]
        if pick_texts:
            phase2_picks_summary = "、".join(pick_texts)
            phase2_first_pick = pick_texts[0]
        else:
            phase2_picks_summary = "(未挑選)"
            phase2_first_pick = "(無)"

        # session start 基準(用於相對時間 placeholder,對 cognitive recall 更友善)
        session_start_ms = snap.get("session_started_at_ms")

        def _modality_zh(m_code: str) -> str:
            return f"『{MODALITY_LABEL.get(m_code, m_code)}』"

        return {
            "n_signals": str(snap.get("n_signals", "若干")),
            "notes_summary": notes_summary,
            "event_count": str(snap.get("event_count", 0)),
            "modality_switch_ts": _format_elapsed(
                modality_switches[0]["timestamp_ms"] if modality_switches else None,
                session_start_ms,
            ),
            "modality_switch_summary": (
                f"把表達模態從{_modality_zh(modality_switches[0]['from'])}切到{_modality_zh(modality_switches[0]['to'])}"
                if modality_switches else "(無)"
            ),
            "reference_open_ts": _format_elapsed(
                reference_opens[0]["timestamp_ms"] if reference_opens else None,
                session_start_ms,
            ),
            "reference_type": (
                f"『{REFERENCE_LABEL.get(reference_opens[0]['ref_type'], reference_opens[0]['ref_type'])}』"
                if reference_opens else "(無)"
            ),
            "stuck_episode_ts": _format_elapsed(
                stuck_episodes[0]["timestamp_ms"] if stuck_episodes else None,
                session_start_ms,
            ),
            "intervention_id": (
                interventions[0]["id"] if interventions else "(無)"
            ),
            "intervention_ts": _format_elapsed(
                interventions[0]["timestamp_ms"] if interventions else None,
                session_start_ms,
            ),
            "intervention_text": (
                interventions[0].get("text", "") if interventions else "(無)"
            ),
            "phase2_transition_ts": _format_elapsed(
                snap.get("phase2_transition_ts"), session_start_ms
            ),
            "phase2_picks_summary": phase2_picks_summary,
            "phase2_first_pick": phase2_first_pick,
        }

    def _build_condition_namespace(self, snap: dict) -> dict[str, Any]:
        return {
            "event_count": snap.get("event_count", 0),
            "modality_switch_count": len(snap.get("modality_switches", [])),
            "reference_browse_count": len(snap.get("reference_opens", [])),
            "intervention_count": len(snap.get("interventions", [])),
            "stuck_episode_count": len(snap.get("stuck_episodes", [])),
            "stuck_episode_flag": len(snap.get("stuck_episodes", [])) > 0,
            "phase2_reached": snap.get("phase2_transition_ts") is not None,
        }

    def _substitute(self, text: str) -> str:
        """Replace {placeholder} with snapshot value(allow digits in key name like phase2_*)."""
        def repl(m: re.Match) -> str:
            key = m.group(1)
            return self.placeholders.get(key, m.group(0))
        return re.sub(r"\{([a-z_0-9]+)\}", repl, text)

    # ───────────── Audit ─────────────

    def _write_audit(self, entry: dict) -> None:
        with open(self.audit_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # ───────────── Question dispatch ─────────────

    def get_next_question(self) -> Optional[dict]:
        """取得當前該問的題目。處理 [VAGUE_ANSWER] / [NO_PROBE] magic markers。"""
        # 跳過直到找到一個能問的題目(避免空 probe 死循環)
        guard = 0
        while self.current_qid_idx < len(self.question_order):
            guard += 1
            if guard > 50:  # safety: shouldn't happen, but prevent infinite loop
                break

            qid = self.question_order[self.current_qid_idx]
            q = self.questions[qid]

            if self.current_probe_level == 0:
                text = q.get("main", "")
                action = "提問"
                display_qid = qid
            elif self.current_probe_level == 1:
                text = q.get("probe_1", "[NO_PROBE_1]")
                action = "追問"
                display_qid = f"{qid}_probe1"
            else:
                text = q.get("probe_2", "[NO_PROBE_2]")
                action = "追問"
                display_qid = f"{qid}_probe2"

            # Magic marker: 沒有實質 probe text → mark vague + 跳下一題
            if text.strip() in SKIP_MARKERS:
                self._write_audit({
                    "role": "system",
                    "marker": "[VAGUE_ANSWER]",
                    "question_id": qid,
                    "reason": f"probe text was {text!r}, skipping to next question",
                })
                self.current_qid_idx += 1
                self.current_probe_level = 0
                self.vague_count_current_q = 0
                continue

            # 有實質題目 → 派發
            self._write_audit({"action": action, "question_id": display_qid, "text": text})
            return {"action": action, "question_id": display_qid, "text": text}

        # 全部問完
        self._write_audit({"action": "結束"})
        return {"action": "結束", "question_id": None, "text": None}

    # ───────────── Answer processing ─────────────

    def record_answer_and_decide(self, answer: str) -> Optional[dict]:
        """記錄 user 答案 → 呼叫 LLM 判定 → 派下一題或 probe。"""
        if self.current_qid_idx >= len(self.question_order):
            return {"action": "結束", "question_id": None, "text": None}

        current_qid = self.question_order[self.current_qid_idx]
        self._write_audit({"role": "user", "answer": answer, "for_question": current_qid})

        # Probe 2 之後直接 mark vague,不再 ask LLM
        if self.current_probe_level >= 2:
            self._write_audit({
                "role": "system", "marker": "[VAGUE_ANSWER]",
                "question_id": current_qid,
                "reason": "probe level 2 reached",
            })
            self.current_qid_idx += 1
            self.current_probe_level = 0
            self.vague_count_current_q = 0
            return self.get_next_question()

        # 呼叫 LLM 判定(放寬的 prompt)
        next_qid = (self.question_order[self.current_qid_idx + 1]
                    if self.current_qid_idx + 1 < len(self.question_order)
                    else "(結束)")
        user_prompt = self._build_judgment_prompt(
            question_text=self.questions[current_qid].get("main", ""),
            answer=answer,
            current_qid=current_qid,
            next_qid=next_qid,
            current_probe=self.current_probe_level,
        )

        payload = {
            "model": self.repro_config["model"],
            "system": self.system_prompt,
            "prompt": user_prompt,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": self.repro_config["temperature"],
                "seed": self.repro_config["seed"],
                "top_p": self.repro_config["top_p"],
                "top_k": self.repro_config["top_k"],
                "num_predict": self.repro_config["num_predict"],
            },
        }
        response = requests.post(self.OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        try:
            decision = json.loads(response.json()["response"])
        except (json.JSONDecodeError, KeyError):
            # LLM 沒回有效 JSON,默認下一題
            decision = {"action": "下一題", "question_id": next_qid}

        self._write_audit({"role": "llm_decision", "decision": decision})

        action = decision.get("action", "下一題")
        if action == "追問":
            self.current_probe_level += 1
            self.vague_count_current_q += 1
            return self.get_next_question()
        else:  # 下一題 / 結束 / 未知 都當下一題處理
            self.current_qid_idx += 1
            self.current_probe_level = 0
            self.vague_count_current_q = 0
            return self.get_next_question()

    def _build_judgment_prompt(self, question_text: str, answer: str,
                                current_qid: str, next_qid: str,
                                current_probe: int) -> str:
        return f"""使用者剛剛對問題的回答是:
問題:「{question_text}」
回答:「{answer}」

判斷:這個回答需要追問嗎?

**「不需要追問」(以下任一種都直接進下一題)**:
- 回答有任何具體 info(名詞、動詞、感覺、原因、cognitive recall)
  例:「按下按鈕」「在想哪個比較重要」「覺得內容夠了」「為了試試這功能」
       「打字打到一半被打斷」「想找靈感」「沒特別想」「凌晨五點才睡」
- 回答誠實表示沒做某事 / 沒印象 / 不適用
  例:「忘了」「沒切模態」「沒有 reference」「沒這個情境」
- 回答點出問題本身對情境不適用
  例:「不懂這題」「我沒有 phase 2」
- 接受 cognitive recall:user 描述當下「在想 X」「覺得 Y」是合法 reflection,
  不是 self-evaluation(self-eval 是「我覺得我自己很 X」這種空泛自評)

**「需要追問」(只有以下情況才追問)**:
- 回答完全空白 / 純標點(例:「?」「。」「嗯」)
- 回答只有「測試」/「test」/「123」 等 placeholder
- 回答完全不對應問題語境(例:問睡眠時數答「水」、問挑哪一項答「跳過」)

**重要原則**:思考、想、考慮、覺得這些 cognitive 詞彙完全合法 — 不需要強迫 user 講物理動作。

當前狀態:
- 當前題 id: {current_qid}
- 當前 probe level: {current_probe}(probe 已 ≥ 2 不會再追問,系統自動跳)
- 下一題 id: {next_qid}

輸出格式(JSON,只一個物件,無其他文字):
- 不需要追問 → {{"action": "下一題", "question_id": "{next_qid}"}}
- 需要追問 → {{"action": "追問", "question_id": "{current_qid}_probe{current_probe + 1}"}}

預設保守:**若難以判斷,選「下一題」**,不要過度追問導致 user 挫敗。"""
