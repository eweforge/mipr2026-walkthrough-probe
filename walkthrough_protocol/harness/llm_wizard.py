"""LLM Wizard:Ollama API 呼叫,介入提示生成 + OpenCC s2twp 後處理。

職責:
1. Load system prompt + reproducibility config
2. Build user prompt from FSM state context
3. 執行頻率上限 + 冷卻
4. 呼叫 Ollama HTTP API(deterministic settings)
5. 對 Ollama 輸出做 OpenCC s2twp 轉換(簡 → 繁台灣)
6. 寫完整 audit trail(raw + final)
"""
import json
import yaml
from pathlib import Path
from typing import Optional
import requests
from opencc import OpenCC


# Taiwan glossary override(OpenCC s2twp 之後再跑這層,修常見誤轉)
# 「干」字 family OpenCC 常誤轉為「幹」,但台灣繁中應該保留「干」
TAIWAN_GLOSSARY_FIXES = {
    "幹擾": "干擾",
    "幹預": "干預",
    "幹涉": "干涉",
    "幹流": "干流",
    "幹貝": "干貝",
    "幹冰": "干冰",
    "幹電池": "乾電池",
}


def _apply_taiwan_glossary(text: str) -> str:
    """OpenCC 之後的人工修正層,處理常見誤轉。"""
    for wrong, right in TAIWAN_GLOSSARY_FIXES.items():
        text = text.replace(wrong, right)
    return text


class LLMWizard:
    OLLAMA_URL = "http://localhost:11434/api/generate"

    def __init__(self, config_dir: Path, audit_path: Path,
                 max_interventions_per_run: int = 3,
                 cooldown_minutes: int = 5,
                 task_prompt: Optional[dict] = None):
        self.config_dir = Path(config_dir)
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)

        # Load system prompt template + format with task_prompt(若有)
        raw_system_prompt = (self.config_dir / "wizard_system_prompt.md").read_text(encoding="utf-8")
        if task_prompt is not None:
            try:
                self.system_prompt = raw_system_prompt.format(**task_prompt)
            except (KeyError, IndexError):
                # Template 沒 placeholder 或 task_prompt 缺鍵 → 直接用原始 prompt
                self.system_prompt = raw_system_prompt
        else:
            self.system_prompt = raw_system_prompt

        # Load reproducibility config
        with open(self.config_dir / "reproducibility_lock.yaml", "r", encoding="utf-8") as f:
            self.repro_config = yaml.safe_load(f)

        # Initialize OpenCC s2twp converter
        self._opencc = OpenCC('s2twp')

        # 頻率上限
        self.max_interventions = max_interventions_per_run
        self.cooldown_ms = cooldown_minutes * 60 * 1000

        # State
        self._intervention_count = 0
        self._last_intervention_ms: Optional[int] = None
        self._intervention_counter = 0

    def generate_intervention(self,
                              persona_description: str,
                              fsm_state: str,
                              dwell_ms: int,
                              task_phase: str,
                              user_modality: str,
                              recent_events: str,
                              previous_interventions: list,
                              now_ms: int,
                              session_elapsed_ms: int = 0,
                              phase_elapsed_ms: int = 0) -> Optional[dict]:
        """生成介入文字。若達頻率上限或冷卻中,return None。

        Args:
            recent_events: user 目前狀態摘要,包含 sticky notes 內容 — wizard 用此
                看 user 寫了什麼,給 content-aware 介入
            session_elapsed_ms: 距 session 啟動已多久
            phase_elapsed_ms: 距當前 phase 啟動已多久
        """
        # 頻率檢查
        if self._intervention_count >= self.max_interventions:
            return None
        if (self._last_intervention_ms is not None
                and now_ms - self._last_intervention_ms < self.cooldown_ms):
            return None

        # Build user prompt — content-aware + time-aware
        prev_text = "\n".join(f"- {p}" for p in previous_interventions) if previous_interventions else "(無)"
        session_min = session_elapsed_ms // 60000
        session_sec = (session_elapsed_ms % 60000) // 1000
        phase_min = phase_elapsed_ms // 60000
        phase_sec = (phase_elapsed_ms % 60000) // 1000
        user_prompt = f"""當前 context:
- Active persona profile: {persona_description}
- 觸發 FSM state: {fsm_state}
- 在此 state 已 dwell: {dwell_ms} 毫秒
- Task phase: {task_phase}
- 距 session 啟動: {session_min} 分 {session_sec} 秒
- 距 phase 啟動: {phase_min} 分 {phase_sec} 秒
- User current modality: {user_modality}
- User 目前已列出的內容(content-aware):
  {recent_events}
- 你之前給過的介入:
{prev_text}

依 system prompt constraints 生成介入。
若 user 已列出具體內容,你的介入應該「貼合他寫的內容」給角度轉換,
例如「你已經想到 X、Y、Z,試試從 W 角度看」這種具體 reference。
若 user 還沒列出內容(剛開始 / no_input),則給通用的 starting point hint。"""

        # 呼叫 Ollama
        payload = {
            "model": self.repro_config["model"],
            "system": self.system_prompt,
            "prompt": user_prompt,
            "stream": False,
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
        data = response.json()
        raw_output = data["response"].strip()

        # OpenCC s2twp post-processing: 簡 → 繁台灣
        final_output = self._opencc.convert(raw_output)
        # Taiwan glossary override(修 OpenCC 誤轉,如 幹擾→干擾)
        final_output = _apply_taiwan_glossary(final_output)

        # 更新 state
        self._intervention_count += 1
        self._last_intervention_ms = now_ms
        self._intervention_counter += 1
        intervention_id = f"int_{self._intervention_counter}"

        # 寫 audit
        audit_entry = {
            "intervention_id": intervention_id,
            "timestamp_ms": now_ms,
            "input_prompt_full": f"[SYSTEM]\n{self.system_prompt}\n\n[USER]\n{user_prompt}",
            "output_raw": raw_output,
            "output_final": final_output,
            "model": self.repro_config["model"],
            "prompt_version": self.repro_config["prompt_version"],
        }
        with open(self.audit_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(audit_entry, ensure_ascii=False) + "\n")

        return {
            "intervention_id": intervention_id,
            "intervention_text": final_output,  # 給呼叫端的是 final (繁中)
            "audit_ref": f"{self.audit_path.name}#L{self._intervention_counter}",
        }
