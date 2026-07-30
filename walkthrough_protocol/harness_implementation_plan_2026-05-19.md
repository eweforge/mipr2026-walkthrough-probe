# 走查執行框架(harness)建構 implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 建構 SC02-EC 走查所需的 Python 執行框架,涵蓋任務介面、事件擷取、FSM 狀態觀察、本地 LLM Wizard + Interviewer(Qwen 2.5 7B via Ollama)、與 CSV+JSONL 雙格式日誌。完成 5/20 EOD 通過 15 分鐘 smoke test,可於 5/21 開始 P01 走查。

**Architecture:** 單一程序 Python 應用程式。元件之間透過事件 queue + 狀態機通訊。LLM 透過本地 Ollama HTTP API 呼叫。所有 LLM 互動 deterministic(temperature=0 + 固定 seed),完整 audit trail。

**Tech Stack:** Python 3.11+ / tkinter(UI)/ pynput(鍵盤擷取)/ python-Levenshtein(rapid_retry 編輯距離)/ requests(Ollama API)/ Ollama + qwen2.5:7b-instruct-q4_K_M / pytest / PyYAML

**Design spec 出處:** `walkthrough_protocol_design_2026-05-18.md`(同目錄)

---

## File Structure

```
walkthrough_protocol/harness/
├── __init__.py
├── main.py                      orchestration,串接所有元件
├── task_interface.py            tkinter UI,兩階段任務 + 側邊面板
├── event_capture.py             鍵盤敲擊計時 + 檔案差異 + user declaration
├── fsm_observer.py              讀事件流 → FSM 狀態 → 觸發轉移
├── llm_wizard.py                Ollama API 呼叫,介入提示生成
├── llm_interviewer.py           chat loop,題目派發,vague 偵測
├── logger.py                    CSV + JSONL 雙格式寫入
└── config/
    ├── reproducibility_lock.yaml    model / temperature / seed pin
    ├── wizard_system_prompt.md       V2-2a 鎖定版
    ├── interviewer_system_prompt.md  V2-3b 鎖定版
    ├── question_bank.json            10 main Q + follow-up probes
    └── puzzle_vars_default.yaml      8 puzzle vars 預設值

walkthrough_protocol/tests/
├── __init__.py
├── test_logger.py
├── test_event_capture.py
├── test_fsm_observer.py
├── test_llm_wizard.py
├── test_llm_interviewer.py
└── fixtures/
    └── sample_events.json
```

每個檔案職責單一,可獨立測試。`main.py` 是唯一的整合點。

---

## Task 0:環境準備與目錄建立(5/19 AM,30 分鐘)

**Files:**
- Create: `walkthrough_protocol/harness/`(目錄)
- Create: `walkthrough_protocol/harness/__init__.py`(空檔)
- Create: `walkthrough_protocol/tests/`(目錄)
- Create: `walkthrough_protocol/tests/__init__.py`(空檔)
- Create: `walkthrough_protocol/harness/config/`(目錄)
- Create: `walkthrough_protocol/requirements.txt`

- [ ] **Step 1:建立目錄結構**

```bash
cd /Users/stella_jheng/Documents/MIPR2026/walkthrough_protocol
mkdir -p harness/config tests/fixtures
touch harness/__init__.py tests/__init__.py
```

- [ ] **Step 2:建立 requirements.txt**

寫入 `walkthrough_protocol/requirements.txt`:
```
pynput==1.7.7
python-Levenshtein==0.25.1
requests==2.32.3
PyYAML==6.0.2
pytest==8.3.3
```

- [ ] **Step 3:安裝相依套件**

```bash
cd /Users/stella_jheng/Documents/MIPR2026/walkthrough_protocol
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

預期輸出:所有套件安裝成功,無 error。

- [ ] **Step 4:Commit**

```bash
git add walkthrough_protocol/harness/ walkthrough_protocol/tests/ walkthrough_protocol/requirements.txt
git commit -m "harness: 建立目錄結構與相依套件清單"
```

---

## Task 1:安裝 Ollama + 下載 Qwen + 中文流暢度測試(5/19 AM,1.5 小時)

**Files:**
- Create: `walkthrough_protocol/harness/config/reproducibility_lock.yaml`

- [ ] **Step 1:安裝 Ollama**

```bash
brew install ollama
```

啟動 Ollama 服務:
```bash
brew services start ollama
```

驗證:
```bash
curl http://localhost:11434/api/version
```
預期輸出:`{"version":"0.x.x"}`

- [ ] **Step 2:下載 Qwen 2.5 7B 量化版**

```bash
ollama pull qwen2.5:7b-instruct-q4_K_M
```

預期:下載約 4.7 GB,~5-10 分鐘(視網速)。

驗證:
```bash
ollama list
```
預期看到 `qwen2.5:7b-instruct-q4_K_M`。

- [ ] **Step 3:中文流暢度 smoke test(5 個 sample STRESS context)**

執行以下測試命令 5 次,每次給不同的 sample context:

```bash
ollama run qwen2.5:7b-instruct-q4_K_M "你的角色:你是一個智慧介入提示系統。當下有一位使用者正在進行思考任務,任務主題是「對遠端工作者而言,最重要的環境訊號是什麼?」目前使用者卡在第一階段(發散階段)已經 4 分鐘,你需要給一段 1-3 句中文提示,要建議性語氣不要命令性語氣,要換角度看問題不是給資訊。請只輸出提示文字本身。"
```

預期輸出:1-3 句流暢中文,語氣為建議性,內容為角度轉換。

5 次測試需要評估:
- 中文是否流暢自然(無明顯翻譯腔)
- 是否守住「建議性語氣」(沒出現「我建議」/「你應該」)
- 是否真的是換角度而非告知資訊
- 長度是否在 1-3 句

若 ≥4 次通過 → 確認用 Qwen。若 <4 次通過 → 進 Step 4 fallback 測試 Llama 3.1 8B。

- [ ] **Step 4(fallback):若 Qwen 不夠,測試 Llama 3.1 8B**

```bash
ollama pull llama3.1:8b-instruct-q4_K_M
ollama run llama3.1:8b-instruct-q4_K_M "[同 Step 3 的 prompt]"
```

評估同 Step 3。決定要用哪個模型。

- [ ] **Step 5:寫入 reproducibility_lock.yaml**

寫入 `walkthrough_protocol/harness/config/reproducibility_lock.yaml`:
```yaml
# Reproducibility lock - 5/19 確認後鎖定
# 所有 LLM 呼叫使用此設定,任何變更 bump version

model: qwen2.5:7b-instruct-q4_K_M  # 若 Step 3 fail 改為 llama3.1:8b-instruct-q4_K_M
temperature: 0                       # load-bearing,greedy decoding
seed: 42                             # 跟 temp=0 一起時冗餘,但 explicit
top_p: 1.0                           # 跟 temp=0 一起時冗餘,但 explicit
top_k: 1                             # 強制單 token 選擇
num_predict: 150                     # Ollama 用 num_predict 不是 max_tokens

prompt_version: v1.0
locked_at: 2026-05-19
locked_by: stella_jheng
smoke_test_pass: true                # Step 3 通過 ≥4/5 才可標 true
notes: |
  5/19 中文流暢度 smoke test 通過 X/5 個 sample STRESS context。
  變更紀錄:
  - frustration_repeat_threshold 從鎖螺絲場景的 2 次/15 秒改為 SC02-EC 認知任務的 2 次/5 分鐘
    (詳見 puzzle_vars_default.yaml)
```

- [ ] **Step 6:Commit**

```bash
git add walkthrough_protocol/harness/config/reproducibility_lock.yaml
git commit -m "harness: 鎖定 LLM 重現性參數(model + temp + seed)"
```

---

## Task 2:寫入 prompt 與 config 檔案(5/19 AM,30 分鐘)

**Files:**
- Create: `walkthrough_protocol/harness/config/wizard_system_prompt.md`
- Create: `walkthrough_protocol/harness/config/interviewer_system_prompt.md`
- Create: `walkthrough_protocol/harness/config/question_bank.json`
- Create: `walkthrough_protocol/harness/config/puzzle_vars_default.yaml`

- [ ] **Step 1:寫入 wizard_system_prompt.md**

逐字複製 design doc V2-2a 的 system prompt(無術語版),寫入 `walkthrough_protocol/harness/config/wizard_system_prompt.md`。

完整內容於 design doc V2-2a 區塊。

- [ ] **Step 2:寫入 interviewer_system_prompt.md**

逐字複製 design doc V2-3b 的 system prompt(無術語版),寫入 `walkthrough_protocol/harness/config/interviewer_system_prompt.md`。

完整內容於 design doc V2-3b 區塊。

- [ ] **Step 3:寫入 question_bank.json**

寫入 `walkthrough_protocol/harness/config/question_bank.json`:
```json
{
  "baseline": [
    {
      "id": "Q1",
      "main": "Phase 1 你列了 N 個訊號,讓你決定停下、進 phase 2 的下一個具體動作是什麼?(按 enter? 移動 cursor? 開新 section?)",
      "probe_1": "具體哪個 keystroke?用動詞描述。",
      "probe_2": "打開該 timestamp 前後 30 秒的 keystroke log,逐字描述輸入序列。"
    },
    {
      "id": "Q2",
      "main": "Phase 2 你挑 3 項時,先挑哪一個 timestamp?第一個選擇前的最後一個動作是什麼?",
      "probe_1": "具體哪個 keystroke 或 cursor 移動?",
      "probe_2": "打開該 timestamp 前 10 秒的 log,逐字描述輸入序列。"
    },
    {
      "id": "Q3",
      "condition": "modality_switch_count > 0",
      "main": "切換 timestamp 是 X,切換前你正在做什麼 keystroke 序列?切換後第一個動作是什麼?",
      "probe_1": "切換前 5 秒的具體動作?",
      "probe_2": "打開切換 timestamp 前後 10 秒的 log。"
    },
    {
      "id": "Q4",
      "condition": "reference_browse_count > 0",
      "main": "Open reference timestamp 是 X,open 完看了哪一段?後續 30 秒內第一個動作是什麼?",
      "probe_1": "具體看了哪段文字?",
      "probe_2": "打開該 timestamp 前後 30 秒的 log。"
    },
    {
      "id": "Q5",
      "condition": "stuck_episode_flag = true",
      "main": "Timestamp X 系統判定你 stuck-episode,當下你的內在狀態用『動作』描述:你的手在做什麼?眼在看什麼?",
      "probe_1": "用動詞描述手的動作。",
      "probe_2": "打開該 timestamp 前 30 秒的 log。"
    },
    {
      "id": "Q6",
      "main": "今天 task 之外有什麼 event 可能影響你的 baseline?(睡眠時數 / 前一晚是否在想 P01)",
      "probe_1": "請給具體數字或時段。",
      "probe_2": "[VAGUE_ANSWER]"
    },
    {
      "id": "Q7",
      "main": "走查中有什麼 unexpected 出現的事?(框架 mis-detect / phase 切換時機怪 / 任何 protocol 沒預期到的)",
      "probe_1": "請給具體 timestamp 或事件。",
      "probe_2": "[VAGUE_ANSWER]"
    }
  ],
  "intervention_additional": [
    {
      "id": "Q5_prime",
      "main": "介入 #N 出現 timestamp 是 X,當下你正在做什麼具體 keystroke / stroke?",
      "probe_1": "具體哪個 keystroke?或哪個 sketch stroke?用動詞描述。",
      "probe_2": "打開該 timestamp 前後 30 秒的 keystroke log,逐字描述輸入序列。"
    },
    {
      "id": "Q8",
      "main": "看到介入 #N 後,你的下一個 keystroke 或 stroke 是什麼?是繼續原方向、修改、還是暫停?",
      "probe_1": "用動詞描述下一個動作。",
      "probe_2": "[VAGUE_ANSWER]"
    },
    {
      "id": "Q9",
      "main": "介入 #N 之後 5 分鐘內,task content 怎麼變化?(用框架提供的 file diff 對照描述)",
      "probe_1": "請對照 file diff 描述變化。",
      "probe_2": "[VAGUE_ANSWER]"
    }
  ],
  "vague_detection_rules": {
    "no_verb": "回答內無動詞 → 含糊",
    "no_specific": "回答內無具體時間戳或具體動作描述 → 含糊"
  }
}
```

- [ ] **Step 4:寫入 puzzle_vars_default.yaml**

寫入 `walkthrough_protocol/harness/config/puzzle_vars_default.yaml`:
```yaml
# 8 個 puzzle vars 預設值(對應 paper §3.8 Table 5)
# 變更紀錄寫入 changelog 區段

hint_delay_ms: 350                     # E.1 提示延遲
hesitation_threshold_ms: 3000          # E.2 STRESS_HESITATION 觸發
reference_browse_threshold_count: 2    # E.3 active_observation 觸發
frustration_repeat_threshold:          # E.4 STRESS_FRUSTRATION 觸發
  count: 2
  window_minutes: 5                    # ★ 變更:從原鎖螺絲場景 15 秒 → 5 分鐘
ai_intervention_enabled: true          # E.5 介入路徑 vs baseline 路徑
intervention_timing_phase: both        # E.6 phase 1 / phase 2 / both / random
intervention_modality: match_user      # E.7 同步 user 模態
intervention_acceptance_threshold: 0.33  # E.8 P02 接受介入機率 uniform prior

# 介入頻率上限(V2-2d / V2-5e)
max_interventions_per_run: 3
intervention_cooldown_minutes: 5

# 情緒訊號門檻(V2-5b)
rapid_retry:
  cycles: 3
  window_seconds: 30
  similarity_threshold: 0.3              # Levenshtein distance / length
large_delete:
  threshold_ratio: 0.8                   # 80% of session content
type_then_cancel:
  count: 2
  window_seconds: 60
  min_chars: 5

changelog:
  - date: 2026-05-18
    change: frustration_repeat_threshold 從 2/15秒 改 2/5分鐘
    reason: 場景從鎖螺絲(週期 12 秒/顆)換為 SC02-EC two-phase cognitive task(認知週期慢)
```

- [ ] **Step 5:Commit**

```bash
git add walkthrough_protocol/harness/config/
git commit -m "harness: 寫入 LLM prompts + question bank + puzzle vars 預設值"
```

---

## Task 3:Logger 模組(5/19 PM,1.5 小時,TDD)

**Files:**
- Create: `walkthrough_protocol/harness/logger.py`
- Create: `walkthrough_protocol/tests/test_logger.py`

職責:寫 event row 到 CSV(即時分析)+ JSONL(巢狀結構保留)。原子寫入(append-only)。

- [ ] **Step 1:寫失敗測試**

寫入 `walkthrough_protocol/tests/test_logger.py`:
```python
import json
import csv
from pathlib import Path
from harness.logger import Logger


def test_logger_writes_csv_and_jsonl(tmp_path):
    """Logger 同時寫 CSV + JSONL,內容對齊"""
    logger = Logger(run_dir=tmp_path, run_id="test_run")

    event = {
        "timestamp_ms": 1716250125345,
        "event_type": "keystroke_burst",
        "state": "BASELINE",
        "modality": "text",
        "duration_ms": 4500,
        "burst_content_diff": "+12 chars: '網路穩定度'",
        "puzzle_vars": {"hesitation_threshold_ms": 3000}
    }

    logger.write_event(event)
    logger.close()

    # CSV 存在且有 row
    csv_path = tmp_path / "walkthrough_log.csv"
    assert csv_path.exists()
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["event_type"] == "keystroke_burst"
    assert rows[0]["state"] == "BASELINE"

    # JSONL 存在且 nested 結構完整
    jsonl_path = tmp_path / "walkthrough_log.jsonl"
    assert jsonl_path.exists()
    with open(jsonl_path, "r", encoding="utf-8") as f:
        line = f.readline()
        parsed = json.loads(line)
    assert parsed["puzzle_vars"]["hesitation_threshold_ms"] == 3000


def test_logger_appends_multiple_events(tmp_path):
    """連續寫多個 event 應該都附加,不覆蓋"""
    logger = Logger(run_dir=tmp_path, run_id="test_run")

    for i in range(3):
        logger.write_event({
            "timestamp_ms": 1000 + i,
            "event_type": "keystroke_burst",
            "state": "BASELINE",
            "modality": "text",
            "duration_ms": 100,
            "puzzle_vars": {}
        })
    logger.close()

    with open(tmp_path / "walkthrough_log.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 3
```

- [ ] **Step 2:跑測試確認 fail**

```bash
cd /Users/stella_jheng/Documents/MIPR2026/walkthrough_protocol
source .venv/bin/activate
python -m pytest tests/test_logger.py -v
```
預期輸出:`ImportError` 或 `ModuleNotFoundError`,因為 logger.py 尚未存在。

- [ ] **Step 3:Implement logger.py**

寫入 `walkthrough_protocol/harness/logger.py`:
```python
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
        # CSV:扁平化(忽略 nested 欄位)
        self._csv_writer.writerow(event)
        self._csv_file.flush()

        # JSONL:完整保留(含 nested puzzle_vars 等)
        self._jsonl_file.write(json.dumps(event, ensure_ascii=False) + "\n")
        self._jsonl_file.flush()

    def close(self) -> None:
        self._csv_file.close()
        self._jsonl_file.close()
```

- [ ] **Step 4:跑測試確認 pass**

```bash
python -m pytest tests/test_logger.py -v
```
預期輸出:`2 passed`。

- [ ] **Step 5:Commit**

```bash
git add walkthrough_protocol/harness/logger.py walkthrough_protocol/tests/test_logger.py
git commit -m "harness: 實作 Logger 模組(CSV + JSONL 雙格式,TDD)"
```

---

## Task 4:Event Capture 模組(5/19 PM,2 小時,TDD)

**Files:**
- Create: `walkthrough_protocol/harness/event_capture.py`
- Create: `walkthrough_protocol/tests/test_event_capture.py`

職責:擷取鍵盤敲擊事件 + 計算 dwell 時間 + 偵測情緒訊號(rapid_retry / large_delete / type_then_cancel)+ 接收 user 主動 declare(模態切換 / 開 reference)。

- [ ] **Step 1:寫失敗測試 - 基本 keystroke 累積**

寫入 `walkthrough_protocol/tests/test_event_capture.py`:
```python
from harness.event_capture import EventCapture, KeystrokeEvent


def test_keystroke_burst_accumulates_chars():
    """連續打字應該累積成一個 burst event"""
    capture = EventCapture()

    capture.on_keystroke("網", timestamp_ms=1000)
    capture.on_keystroke("路", timestamp_ms=1100)
    capture.on_keystroke("穩", timestamp_ms=1200)

    # 模擬 burst 結束(2 秒無輸入)
    burst = capture.flush_burst(now_ms=3300)

    assert burst is not None
    assert burst.content_diff == "+3 chars: '網路穩'"
    assert burst.duration_ms == 200


def test_pre_expression_dwell_calculated():
    """進入 phase 後到第一個 keystroke 的時間 = pre_expression_dwell"""
    capture = EventCapture()

    capture.mark_phase_start(timestamp_ms=1000)
    capture.on_keystroke("網", timestamp_ms=4500)

    assert capture.pre_expression_dwell_ms == 3500
```

- [ ] **Step 2:寫失敗測試 - 情緒訊號 large_delete**

附加到 `test_event_capture.py`:
```python
def test_large_delete_detected():
    """單次連續退格移除 ≥80% session 內容應觸發 large_delete"""
    capture = EventCapture()
    capture.set_thresholds(large_delete_ratio=0.8)

    # 累積 10 字內容
    for i, ch in enumerate("環境訊號很重要的"):
        capture.on_keystroke(ch, timestamp_ms=1000 + i * 100)

    # 一次退格 9 字(90% > 80% 閾值)
    capture.on_backspace_burst(count=9, timestamp_ms=2000)

    assert capture.emotion_signals["large_delete"] is True
```

- [ ] **Step 3:寫失敗測試 - 情緒訊號 type_then_cancel**

附加到 `test_event_capture.py`:
```python
def test_type_then_cancel_detected():
    """60 秒內 ≥2 次「輸入 ≥5 字後立即 undo」應觸發 type_then_cancel"""
    capture = EventCapture()
    capture.set_thresholds(type_then_cancel_count=2,
                           type_then_cancel_window_seconds=60,
                           type_then_cancel_min_chars=5)

    # 第一次:打 6 字後 undo
    for i, ch in enumerate("環境訊號很多"):
        capture.on_keystroke(ch, timestamp_ms=1000 + i * 100)
    capture.on_undo(timestamp_ms=2000)

    # 第二次:打 5 字後 undo(30 秒內)
    for i, ch in enumerate("空氣品質"):
        capture.on_keystroke(ch, timestamp_ms=30000 + i * 100)
    capture.on_undo(timestamp_ms=31000)

    assert capture.emotion_signals["type_then_cancel"] is True
```

- [ ] **Step 4:寫失敗測試 - 情緒訊號 rapid_retry(編輯距離)**

附加到 `test_event_capture.py`:
```python
def test_rapid_retry_detected_with_levenshtein():
    """30 秒內 ≥3 次「輸入 X → 刪除 → 重輸相似 X」應觸發 rapid_retry"""
    capture = EventCapture()
    capture.set_thresholds(rapid_retry_cycles=3,
                           rapid_retry_window_seconds=30,
                           rapid_retry_similarity_threshold=0.3)

    # 循環 1:「網路穩定度」→ delete → 「網路穩定性」(編輯距離 1/5 = 20% < 30%)
    capture.on_type_segment("網路穩定度", timestamp_ms=1000)
    capture.on_delete_segment("網路穩定度", timestamp_ms=2000)
    capture.on_type_segment("網路穩定性", timestamp_ms=3000)

    # 循環 2:「網路穩定性」→ delete → 「網路穩定感」
    capture.on_delete_segment("網路穩定性", timestamp_ms=5000)
    capture.on_type_segment("網路穩定感", timestamp_ms=7000)

    # 循環 3:「網路穩定感」→ delete → 「網路穩定」
    capture.on_delete_segment("網路穩定感", timestamp_ms=10000)
    capture.on_type_segment("網路穩定", timestamp_ms=12000)

    assert capture.emotion_signals["rapid_retry"] is True


def test_rapid_retry_NOT_detected_when_dissimilar():
    """編輯距離大於閾值不應觸發"""
    capture = EventCapture()
    capture.set_thresholds(rapid_retry_cycles=3,
                           rapid_retry_window_seconds=30,
                           rapid_retry_similarity_threshold=0.3)

    # 「網路穩定度」→ 「空氣品質好」(編輯距離 ~5/5 = 100% > 30%)
    capture.on_type_segment("網路穩定度", timestamp_ms=1000)
    capture.on_delete_segment("網路穩定度", timestamp_ms=2000)
    capture.on_type_segment("空氣品質好", timestamp_ms=3000)

    assert capture.emotion_signals["rapid_retry"] is False
```

- [ ] **Step 5:寫失敗測試 - User declaration(模態切換 / 開 reference)**

附加到 `test_event_capture.py`:
```python
def test_modality_switch_recorded():
    """User declare 模態切換應被記錄"""
    capture = EventCapture()
    capture.declare_modality_switch(from_modality="text", to_modality="sketch",
                                     timestamp_ms=5000)

    assert capture.modality_switches == [
        {"from": "text", "to": "sketch", "timestamp_ms": 5000}
    ]


def test_reference_open_recorded():
    """User declare 開啟 reference 應被記錄"""
    capture = EventCapture()
    capture.declare_reference_open(ref_type="text_doc", timestamp_ms=10000)
    capture.declare_reference_open(ref_type="image", timestamp_ms=20000)

    assert capture.reference_browse_count == 2
    assert capture.reference_browse_diversity == 2
```

- [ ] **Step 6:跑測試確認全 fail**

```bash
python -m pytest tests/test_event_capture.py -v
```
預期:所有測試 ImportError(`event_capture` 尚未存在)。

- [ ] **Step 7:Implement event_capture.py**

寫入 `walkthrough_protocol/harness/event_capture.py`:
```python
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
        # 基本 keystroke 狀態
        self._current_burst_chars: list[str] = []
        self._current_burst_start_ms: Optional[int] = None
        self._last_keystroke_ms: Optional[int] = None
        self._phase_start_ms: Optional[int] = None
        self.pre_expression_dwell_ms: Optional[int] = None

        # 內容累積追蹤
        self._session_content_length = 0
        self._segments_history: list[tuple[str, int, str]] = []  # (content, ts, action)

        # User declarations
        self.modality_switches: list[dict] = []
        self.reference_opens: list[dict] = []

        # 情緒訊號旗標
        self.emotion_signals = {
            "rapid_retry": False,
            "large_delete": False,
            "type_then_cancel": False,
        }

        # 情緒訊號暫存(供 detection)
        self._type_cancel_events: list[int] = []  # timestamps of type-then-cancel

        # 預設門檻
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
        # 計算 pre_expression_dwell(首次 keystroke)
        if (self._phase_start_ms is not None
                and self.pre_expression_dwell_ms is None):
            self.pre_expression_dwell_ms = timestamp_ms - self._phase_start_ms

        # 累積 burst
        if self._current_burst_start_ms is None:
            self._current_burst_start_ms = timestamp_ms
        self._current_burst_chars.append(char)
        self._last_keystroke_ms = timestamp_ms
        self._session_content_length += 1

    def flush_burst(self, now_ms: int) -> Optional[KeystrokeEvent]:
        """若距上一個 keystroke 已超過 BURST_GAP_MS,結束當前 burst。"""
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

        # Reset
        self._current_burst_chars = []
        self._current_burst_start_ms = None

        return burst

    def on_backspace_burst(self, count: int, timestamp_ms: int) -> None:
        """連續退格事件 — 觸發 large_delete 偵測。"""
        if self._session_content_length == 0:
            return
        ratio = count / self._session_content_length
        if ratio >= self._thresholds["large_delete_ratio"]:
            self.emotion_signals["large_delete"] = True
        self._session_content_length = max(0, self._session_content_length - count)

    def on_undo(self, timestamp_ms: int) -> None:
        """Undo / escape / Ctrl-Z 事件 — 觸發 type_then_cancel 偵測。"""
        # 檢查當前 burst 是否 ≥ min_chars
        if len(self._current_burst_chars) >= self._thresholds["type_then_cancel_min_chars"]:
            self._type_cancel_events.append(timestamp_ms)

        # 清除窗格外的事件
        window_ms = self._thresholds["type_then_cancel_window_seconds"] * 1000
        self._type_cancel_events = [
            t for t in self._type_cancel_events if timestamp_ms - t <= window_ms
        ]

        if len(self._type_cancel_events) >= self._thresholds["type_then_cancel_count"]:
            self.emotion_signals["type_then_cancel"] = True

        # 清空當前 burst
        self._current_burst_chars = []
        self._current_burst_start_ms = None

    def on_type_segment(self, content: str, timestamp_ms: int) -> None:
        """高層級:user 輸入一段內容(用於 rapid_retry 偵測)。"""
        self._segments_history.append((content, timestamp_ms, "type"))
        self._check_rapid_retry(timestamp_ms)

    def on_delete_segment(self, content: str, timestamp_ms: int) -> None:
        """高層級:user 刪除一段內容(用於 rapid_retry 偵測)。"""
        self._segments_history.append((content, timestamp_ms, "delete"))

    def _check_rapid_retry(self, now_ms: int) -> None:
        """偵測 30 秒內 ≥3 次「type → delete → type 相似」循環。"""
        window_ms = self._thresholds["rapid_retry_window_seconds"] * 1000
        similarity_threshold = self._thresholds["rapid_retry_similarity_threshold"]
        required_cycles = self._thresholds["rapid_retry_cycles"]

        # 取窗格內的 history
        recent = [(c, t, a) for c, t, a in self._segments_history if now_ms - t <= window_ms]

        # 計算循環數:type X → delete X → type Y (where Y similar to X)
        cycles = 0
        i = 0
        while i + 2 < len(recent):
            c1, _, a1 = recent[i]
            c2, _, a2 = recent[i + 1]
            c3, _, a3 = recent[i + 2]
            if a1 == "type" and a2 == "delete" and a3 == "type":
                if c1 == c2:  # delete 的就是剛 type 的
                    distance = Levenshtein.distance(c1, c3)
                    if distance / max(len(c1), 1) <= similarity_threshold:
                        cycles += 1
                        i += 2  # 跳到 c3 當下一個 c1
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
```

- [ ] **Step 8:跑測試確認 pass**

```bash
python -m pytest tests/test_event_capture.py -v
```
預期:7 個測試全 pass。

- [ ] **Step 9:Commit**

```bash
git add walkthrough_protocol/harness/event_capture.py walkthrough_protocol/tests/test_event_capture.py
git commit -m "harness: 實作 EventCapture(keystroke + 情緒訊號 + declarations,TDD)"
```

---

## Task 5:Task Interface UI(5/19 PM,2 小時,手動測試)

**Files:**
- Create: `walkthrough_protocol/harness/task_interface.py`

職責:tkinter 視窗顯示兩階段任務 + 側邊面板讓 user declare 模態切換 / 開 reference。Persona banner ambient marker(V1-2 系統狀態)。

注意:tkinter UI 自動化測試困難,本任務主要用手動 smoke test 驗證。但邏輯部分(階段切換 callback)可單元測試。

- [ ] **Step 1:Implement task_interface.py**

寫入 `walkthrough_protocol/harness/task_interface.py`:
```python
"""任務介面:tkinter UI 顯示兩階段認知任務 + 側邊面板宣告。

設計原則:
- Phase 1 / Phase 2 切換 = 開新 section #(user 按按鈕 declare)
- Persona banner = 系統狀態(顯示 active persona,不是 user ritual)
- 側邊面板按鈕:declare 模態切換、開啟 reference、結束 run
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable
import time


class TaskInterface:
    """tkinter UI for SC02-EC two-phase cognitive task."""

    def __init__(self,
                 active_persona: str,  # "P01" or "P02"
                 condition: str,        # "baseline" or "intervention"
                 on_keystroke: Callable[[str, int], None],
                 on_modality_switch: Callable[[str, str, int], None],
                 on_reference_open: Callable[[str, int], None],
                 on_phase_transition: Callable[[int, int], None],
                 on_run_end: Callable[[], None]):
        self.root = tk.Tk()
        self.root.title(f"走查 - {active_persona} {condition}")
        self.root.geometry("1000x700")

        # Callbacks
        self.on_keystroke = on_keystroke
        self.on_modality_switch = on_modality_switch
        self.on_reference_open = on_reference_open
        self.on_phase_transition = on_phase_transition
        self.on_run_end = on_run_end

        # 狀態
        self.current_phase = 1
        self.current_modality = "text"

        # Banner(persona + condition)
        banner = tk.Frame(self.root, bg="#2c3e50", height=40)
        banner.pack(fill=tk.X)
        banner_text = f"ACTIVE PERSONA: {active_persona}  |  CONDITION: {condition}  |  PHASE: 1 (發散)"
        self.banner_label = tk.Label(banner, text=banner_text,
                                     bg="#2c3e50", fg="white",
                                     font=("Arial", 14, "bold"))
        self.banner_label.pack(pady=8)

        # 主區:任務文字編輯區
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 任務題目
        task_label = tk.Label(main_frame,
                              text="任務:對遠端工作者而言,最重要的環境訊號是什麼?\n"
                                   "Phase 1(發散):列舉環境訊號,不設下限\n"
                                   "Phase 2(聚斂):挑 3 項並用文字說明選擇理由",
                              font=("Arial", 12), justify=tk.LEFT)
        task_label.pack(anchor=tk.W, pady=(0, 10))

        # 文字編輯區
        self.text_area = tk.Text(main_frame, font=("Menlo", 14), wrap=tk.WORD)
        self.text_area.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        self.text_area.bind("<KeyPress>", self._on_key_press)

        # 側邊面板
        side_panel = tk.Frame(main_frame, width=200, bg="#ecf0f1")
        side_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        side_panel.pack_propagate(False)

        tk.Label(side_panel, text="側邊面板", bg="#ecf0f1",
                font=("Arial", 12, "bold")).pack(pady=10)

        # 模態切換按鈕
        tk.Label(side_panel, text="切換到模態:", bg="#ecf0f1").pack(pady=(10, 2))
        for modality in ["text", "sketch", "diagram"]:
            btn = ttk.Button(side_panel, text=modality,
                            command=lambda m=modality: self._switch_modality(m))
            btn.pack(pady=2)

        # 開啟 reference 按鈕
        tk.Label(side_panel, text="開啟 reference:", bg="#ecf0f1").pack(pady=(20, 2))
        for ref_type in ["text_doc", "image", "video"]:
            btn = ttk.Button(side_panel, text=ref_type,
                            command=lambda r=ref_type: self._open_reference(r))
            btn.pack(pady=2)

        # Phase 切換
        tk.Label(side_panel, text="任務階段:", bg="#ecf0f1").pack(pady=(20, 2))
        self.phase_btn = ttk.Button(side_panel, text="進入 Phase 2",
                                     command=self._transition_phase)
        self.phase_btn.pack(pady=2)

        # 結束 run
        tk.Label(side_panel, text="", bg="#ecf0f1").pack(pady=10)
        end_btn = ttk.Button(side_panel, text="結束 run",
                             command=self._end_run)
        end_btn.pack(pady=2)

        # 介入顯示區(初始隱藏)
        self.intervention_label = tk.Label(self.root, text="",
                                            bg="#f39c12", fg="black",
                                            font=("Arial", 12), wraplength=900)

    def _on_key_press(self, event) -> None:
        if event.char:
            ts = int(time.time() * 1000)
            self.on_keystroke(event.char, ts)

    def _switch_modality(self, new_modality: str) -> None:
        ts = int(time.time() * 1000)
        old = self.current_modality
        self.on_modality_switch(old, new_modality, ts)
        self.current_modality = new_modality

    def _open_reference(self, ref_type: str) -> None:
        ts = int(time.time() * 1000)
        self.on_reference_open(ref_type, ts)

    def _transition_phase(self) -> None:
        if self.current_phase == 1:
            self.current_phase = 2
            self.banner_label.config(
                text=self.banner_label.cget("text").replace("PHASE: 1 (發散)", "PHASE: 2 (聚斂)")
            )
            self.phase_btn.config(state=tk.DISABLED)
            ts = int(time.time() * 1000)
            self.on_phase_transition(1, ts)

    def _end_run(self) -> None:
        self.on_run_end()
        self.root.destroy()

    def show_intervention(self, text: str) -> None:
        """顯示介入提示在頂部(60-120 秒後自動隱藏)。"""
        self.intervention_label.config(text=f"💡 介入提示: {text}")
        self.intervention_label.pack(fill=tk.X, padx=10, pady=5)
        # 120 秒後自動隱藏
        self.root.after(120000, lambda: self.intervention_label.pack_forget())

    def run(self) -> None:
        self.root.mainloop()
```

- [ ] **Step 2:手動 smoke test(視覺驗證,不寫單元測試)**

寫入測試腳本 `walkthrough_protocol/tests/manual_smoke_task_interface.py`:
```python
"""手動 smoke test:啟動 UI,確認所有按鈕 callback 觸發。"""
from harness.task_interface import TaskInterface


def main():
    events_log = []

    def log_key(ch, ts):
        events_log.append(("key", ch, ts))
        print(f"[KEY] {ch} @ {ts}")

    def log_modality(old, new, ts):
        events_log.append(("modality", old, new, ts))
        print(f"[MODALITY] {old} → {new} @ {ts}")

    def log_ref(rt, ts):
        events_log.append(("ref", rt, ts))
        print(f"[REF] {rt} @ {ts}")

    def log_phase(old_phase, ts):
        events_log.append(("phase", old_phase, ts))
        print(f"[PHASE] from {old_phase} @ {ts}")

    def log_end():
        events_log.append(("end",))
        print(f"[END] events_log len: {len(events_log)}")

    ui = TaskInterface(
        active_persona="P01",
        condition="baseline",
        on_keystroke=log_key,
        on_modality_switch=log_modality,
        on_reference_open=log_ref,
        on_phase_transition=log_phase,
        on_run_end=log_end,
    )

    # 5 秒後彈出測試介入
    ui.root.after(5000, lambda: ui.show_intervention("試試從 ambient 角度看環境訊號"))
    ui.run()


if __name__ == "__main__":
    main()
```

執行:
```bash
cd /Users/stella_jheng/Documents/MIPR2026/walkthrough_protocol
source .venv/bin/activate
python -m tests.manual_smoke_task_interface
```

預期:
- UI 開啟,banner 顯示「ACTIVE PERSONA: P01 | CONDITION: baseline | PHASE: 1 (發散)」
- 文字編輯區可打字,console 印 `[KEY]`
- 點側邊「sketch」按鈕,console 印 `[MODALITY] text → sketch`
- 點「text_doc」按鈕,console 印 `[REF] text_doc`
- 5 秒後頂部出現橙色介入提示
- 點「進入 Phase 2」按鈕,banner 改為「PHASE: 2 (聚斂)」
- 點「結束 run」按鈕,console 印 `[END]` + UI 關閉

- [ ] **Step 3:Commit**

```bash
git add walkthrough_protocol/harness/task_interface.py walkthrough_protocol/tests/manual_smoke_task_interface.py
git commit -m "harness: 實作 TaskInterface UI(tkinter + 側邊面板)"
```

---

## Task 6:FSM Observer 模組(5/20 AM,2.5 小時,TDD)

**Files:**
- Create: `walkthrough_protocol/harness/fsm_observer.py`
- Create: `walkthrough_protocol/tests/test_fsm_observer.py`
- Modify: 整合 `event_capture.py` 的 EmotionSignals

職責:讀事件流 → 更新 FSM 狀態 → 觸發狀態轉移事件。按 V2-5a 規則實作四個 STRESS 狀態的觸發條件。

- [ ] **Step 1:寫失敗測試 - BASELINE → STRESS_HESITATION**

寫入 `walkthrough_protocol/tests/test_fsm_observer.py`:
```python
from harness.fsm_observer import FSMObserver, FSMState


def test_baseline_to_stress_hesitation():
    """pre_expression_dwell > 3000 應觸發 STRESS_HESITATION"""
    observer = FSMObserver(hesitation_threshold_ms=3000)

    observer.mark_phase_start(timestamp_ms=1000)
    # 4000ms 後才第一個 keystroke → dwell = 3500 > 3000
    observer.on_first_keystroke(timestamp_ms=4500)

    assert observer.current_state == FSMState.STRESS_HESITATION


def test_baseline_no_hesitation_when_quick():
    """快速 keystroke(dwell < 3000)應維持 BASELINE"""
    observer = FSMObserver(hesitation_threshold_ms=3000)

    observer.mark_phase_start(timestamp_ms=1000)
    observer.on_first_keystroke(timestamp_ms=2500)  # dwell = 1500

    assert observer.current_state == FSMState.BASELINE
```

- [ ] **Step 2:寫失敗測試 - STRESS_FAILURE 觸發**

附加:
```python
def test_stress_failure_when_no_content_growth():
    """5 分鐘窗格內淨內容成長 < 10 字 + 有 keystroke → STRESS_FAILURE"""
    observer = FSMObserver(hesitation_threshold_ms=3000)
    observer.current_state = FSMState.BASELINE

    # 5 分鐘窗格內有 keystroke 但內容只長 5 字
    observer.on_window_review(
        window_start_ms=0,
        window_end_ms=300000,  # 5 分鐘
        keystroke_count=50,
        net_content_growth=5,
    )

    assert observer.current_state == FSMState.STRESS_FAILURE


def test_failure_subtype_revision_heavy():
    """鍵盤敲擊 > 50 + 內容成長 < 10 → revision_heavy"""
    observer = FSMObserver(hesitation_threshold_ms=3000)
    observer.on_window_review(
        window_start_ms=0,
        window_end_ms=300000,
        keystroke_count=60,
        net_content_growth=5,
    )

    assert observer.failure_subtype == "revision_heavy"


def test_failure_subtype_stagnation():
    """鍵盤敲擊 < 5 + 內容成長 < 5 → stagnation"""
    observer = FSMObserver(hesitation_threshold_ms=3000)
    observer.on_window_review(
        window_start_ms=0,
        window_end_ms=300000,
        keystroke_count=3,
        net_content_growth=2,
    )

    assert observer.failure_subtype == "stagnation"
```

- [ ] **Step 3:寫失敗測試 - STRESS_FRUSTRATION 觸發**

附加:
```python
def test_stress_frustration_requires_failure_repeat_AND_emotion():
    """5 分鐘窗格內 ≥2 次進 STRESS_FAILURE + ≥1 個情緒訊號 → STRESS_FRUSTRATION"""
    observer = FSMObserver(hesitation_threshold_ms=3000,
                           frustration_window_minutes=5,
                           frustration_repeat_count=2)

    observer.record_failure_entry(timestamp_ms=10000)
    observer.record_failure_entry(timestamp_ms=200000)  # 3 分鐘後第二次
    # 加上情緒訊號
    observer.report_emotion_signal("rapid_retry", timestamp_ms=210000)

    observer.check_frustration_trigger(now_ms=210000)
    assert observer.current_state == FSMState.STRESS_FRUSTRATION


def test_no_frustration_without_emotion_signal():
    """只有 STRESS_FAILURE 累積但無情緒訊號 → 不觸發 FRUSTRATION"""
    observer = FSMObserver(hesitation_threshold_ms=3000,
                           frustration_window_minutes=5,
                           frustration_repeat_count=2)

    observer.record_failure_entry(timestamp_ms=10000)
    observer.record_failure_entry(timestamp_ms=200000)
    # 沒情緒訊號

    observer.check_frustration_trigger(now_ms=210000)
    assert observer.current_state != FSMState.STRESS_FRUSTRATION
```

- [ ] **Step 4:寫失敗測試 - STRESS_REJECTION 觸發**

附加:
```python
def test_stress_rejection_when_intervention_ignored():
    """介入後 30 秒內 user 下個 keystroke 不修改原方向 → STRESS_REJECTION"""
    observer = FSMObserver(hesitation_threshold_ms=3000)
    observer.current_state = FSMState.STRESS_FRUSTRATION

    observer.on_intervention_shown(intervention_id="int_1",
                                    timestamp_ms=10000,
                                    intervention_text="試試 X 角度")

    # 25 秒後 user 繼續原方向(沒修改)
    observer.on_post_intervention_keystroke(
        intervention_id="int_1",
        timestamp_ms=35000,
        modified_original=False,
    )

    assert observer.current_state == FSMState.STRESS_REJECTION


def test_acceptance_when_intervention_modified():
    """介入後 30 秒內 user 修改原方向 → 不進 REJECTION"""
    observer = FSMObserver(hesitation_threshold_ms=3000)
    observer.current_state = FSMState.STRESS_FRUSTRATION

    observer.on_intervention_shown(intervention_id="int_1",
                                    timestamp_ms=10000,
                                    intervention_text="試試 X 角度")

    observer.on_post_intervention_keystroke(
        intervention_id="int_1",
        timestamp_ms=20000,
        modified_original=True,
    )

    assert observer.current_state != FSMState.STRESS_REJECTION
```

- [ ] **Step 5:寫失敗測試 - 異常轉移偵測**

附加:
```python
def test_anomalous_transition_flagged():
    """BASELINE → STRESS_FRUSTRATION 直接跳應被標記為 anomalous"""
    observer = FSMObserver(hesitation_threshold_ms=3000)
    observer.current_state = FSMState.BASELINE

    transition = observer.attempt_transition(
        to_state=FSMState.STRESS_FRUSTRATION,
        trigger_event="forced_test"
    )

    assert transition["anomalous_transition"] is True
    assert observer.current_state == FSMState.STRESS_FRUSTRATION  # 不阻止,只標
```

- [ ] **Step 6:跑測試確認全 fail**

```bash
python -m pytest tests/test_fsm_observer.py -v
```

- [ ] **Step 7:Implement fsm_observer.py**

寫入 `walkthrough_protocol/harness/fsm_observer.py`:
```python
"""FSM 狀態觀察器:依 V2-5a 規則從事件流推導狀態轉移。

8 個狀態:
- BASELINE / AMUSEMENT_SUCCESS / ACTIVE_OBSERVATION / TIMEOUT_OR_FAIL
- STRESS_HESITATION / STRESS_FAILURE / STRESS_FRUSTRATION / STRESS_REJECTION

合法轉移定義於 ALLOWED_TRANSITIONS。異常轉移不阻止,但標 flag。
"""
from dataclasses import dataclass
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


# 合法轉移(V2-5e 第二層 fallback 參考)
ALLOWED_TRANSITIONS: set[tuple[FSMState, FSMState]] = {
    (FSMState.BASELINE, FSMState.STRESS_HESITATION),
    (FSMState.STRESS_HESITATION, FSMState.BASELINE),
    (FSMState.STRESS_HESITATION, FSMState.STRESS_FAILURE),
    (FSMState.BASELINE, FSMState.STRESS_FAILURE),
    (FSMState.STRESS_FAILURE, FSMState.BASELINE),
    (FSMState.STRESS_FAILURE, FSMState.STRESS_FRUSTRATION),
    (FSMState.STRESS_FRUSTRATION, FSMState.STRESS_REJECTION),
    (FSMState.STRESS_FRUSTRATION, FSMState.AMUSEMENT_SUCCESS),
    (FSMState.STRESS_REJECTION, FSMState.BASELINE),
    (FSMState.STRESS_REJECTION, FSMState.STRESS_FAILURE),
    (FSMState.BASELINE, FSMState.ACTIVE_OBSERVATION),
    (FSMState.ACTIVE_OBSERVATION, FSMState.BASELINE),
    (FSMState.BASELINE, FSMState.AMUSEMENT_SUCCESS),
    (FSMState.AMUSEMENT_SUCCESS, FSMState.BASELINE),
}


class FSMObserver:
    def __init__(self,
                 hesitation_threshold_ms: int = 3000,
                 frustration_window_minutes: int = 5,
                 frustration_repeat_count: int = 2):
        self.current_state = FSMState.BASELINE
        self.hesitation_threshold_ms = hesitation_threshold_ms
        self.frustration_window_ms = frustration_window_minutes * 60 * 1000
        self.frustration_repeat_count = frustration_repeat_count

        self._phase_start_ms: Optional[int] = None
        self._first_keystroke_done = False
        self._failure_entries: list[int] = []
        self._emotion_signals: dict[str, int] = {}  # signal_name → timestamp_ms

        self.failure_subtype: Optional[str] = None
        self._active_interventions: dict[str, dict] = {}  # int_id → state

    def mark_phase_start(self, timestamp_ms: int) -> None:
        self._phase_start_ms = timestamp_ms
        self._first_keystroke_done = False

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
                         net_content_growth: int) -> dict:
        """5 分鐘窗格 review,判定是否進 STRESS_FAILURE。"""
        if keystroke_count > 0 and net_content_growth < 10:
            # 判定 subtype
            if keystroke_count > 50 and net_content_growth < 10:
                self.failure_subtype = "revision_heavy"
            elif keystroke_count < 5 and net_content_growth < 5:
                self.failure_subtype = "stagnation"
            else:
                self.failure_subtype = "mixed"

            return self.attempt_transition(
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
        return {}

    def record_failure_entry(self, timestamp_ms: int) -> None:
        """記錄一次進入 STRESS_FAILURE 的時間。"""
        self._failure_entries.append(timestamp_ms)

    def report_emotion_signal(self, signal_name: str, timestamp_ms: int) -> None:
        """從 EventCapture 接收情緒訊號旗標。"""
        self._emotion_signals[signal_name] = timestamp_ms

    def check_frustration_trigger(self, now_ms: int) -> dict:
        """檢查是否該進 STRESS_FRUSTRATION:窗格內 ≥2 failure + ≥1 emotion signal。"""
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

    def on_intervention_shown(self, intervention_id: str,
                              timestamp_ms: int,
                              intervention_text: str) -> None:
        self._active_interventions[intervention_id] = {
            "shown_at_ms": timestamp_ms,
            "text": intervention_text,
            "responded": False,
        }

    def on_post_intervention_keystroke(self, intervention_id: str,
                                        timestamp_ms: int,
                                        modified_original: bool) -> dict:
        """介入後 user 的下個 keystroke。判定 accept/ignore。"""
        if intervention_id not in self._active_interventions:
            return {}

        intervention = self._active_interventions[intervention_id]
        elapsed = timestamp_ms - intervention["shown_at_ms"]
        if elapsed > 30000:
            return {}  # 超過 30 秒視窗,不算這次介入的 reaction

        intervention["responded"] = True

        if not modified_original:
            return self.attempt_transition(
                to_state=FSMState.STRESS_REJECTION,
                trigger_event="E007_rejection",
                trigger_details={
                    "intervention_id": intervention_id,
                    "response_latency_ms": elapsed,
                },
            )
        return {}

    def attempt_transition(self,
                           to_state: FSMState,
                           trigger_event: str,
                           trigger_details: Optional[dict] = None) -> dict:
        """嘗試狀態轉移,標 anomalous 旗標但不阻止。"""
        from_state = self.current_state
        is_allowed = (from_state, to_state) in ALLOWED_TRANSITIONS

        transition = {
            "event_type": "fsm_transition",
            "state_from": from_state.value,
            "state_to": to_state.value,
            "trigger_event": trigger_event,
            "trigger_details": trigger_details or {},
            "anomalous_transition": not is_allowed,
        }

        self.current_state = to_state

        # 若進 STRESS_FAILURE,記錄入口時間(供 frustration 偵測)
        if to_state == FSMState.STRESS_FAILURE:
            self.record_failure_entry(trigger_details.get("window_end_ms", 0) if trigger_details else 0)

        return transition
```

- [ ] **Step 8:跑測試確認 pass**

```bash
python -m pytest tests/test_fsm_observer.py -v
```
預期:8 個測試全 pass。

- [ ] **Step 9:Commit**

```bash
git add walkthrough_protocol/harness/fsm_observer.py walkthrough_protocol/tests/test_fsm_observer.py
git commit -m "harness: 實作 FSMObserver(8 狀態 + V2-5a 偵測規則,TDD)"
```

---

## Task 7:LLM Wizard 模組(5/20 AM,1.5 小時,TDD with mocked Ollama)

**Files:**
- Create: `walkthrough_protocol/harness/llm_wizard.py`
- Create: `walkthrough_protocol/tests/test_llm_wizard.py`

職責:組合 prompt → 呼叫 Ollama API → 回介入文字。執行頻率上限(60 分鐘 3 次 + 5 分鐘冷卻)。記錄完整 audit trail。

- [ ] **Step 1:寫失敗測試 - 基本介入生成(mock Ollama)**

寫入 `walkthrough_protocol/tests/test_llm_wizard.py`:
```python
import json
from unittest.mock import patch, MagicMock
from pathlib import Path
from harness.llm_wizard import LLMWizard


def test_wizard_calls_ollama_with_full_prompt(tmp_path):
    """Wizard 應該 build prompt 並呼叫 Ollama,回介入文字"""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "wizard_system_prompt.md").write_text("你是介入提示系統。", encoding="utf-8")
    (config_dir / "reproducibility_lock.yaml").write_text("""
model: qwen2.5:7b-instruct-q4_K_M
temperature: 0
seed: 42
top_p: 1.0
top_k: 1
num_predict: 150
""", encoding="utf-8")

    audit_path = tmp_path / "wizard_audit.jsonl"

    wizard = LLMWizard(
        config_dir=config_dir,
        audit_path=audit_path,
        max_interventions_per_run=3,
        cooldown_minutes=5,
    )

    with patch("harness.llm_wizard.requests.post") as mock_post:
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "response": "試試從 ambient 角度看環境訊號",
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        result = wizard.generate_intervention(
            persona_description="P01 偏聚斂",
            fsm_state="STRESS_FRUSTRATION",
            dwell_ms=120000,
            task_phase="phase 1",
            user_modality="text",
            recent_events="打了 5 個字後 stuck",
            previous_interventions=[],
            now_ms=300000,
        )

    assert result is not None
    assert "intervention_text" in result
    assert result["intervention_text"] == "試試從 ambient 角度看環境訊號"

    # 驗證 Ollama 呼叫的 payload
    call_args = mock_post.call_args
    assert "qwen2.5" in str(call_args)
    assert call_args.kwargs["json"]["options"]["temperature"] == 0


def test_wizard_enforces_max_interventions_cap(tmp_path):
    """超過 max_interventions_per_run 應該 return None"""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "wizard_system_prompt.md").write_text("test", encoding="utf-8")
    (config_dir / "reproducibility_lock.yaml").write_text("""
model: qwen2.5:7b-instruct-q4_K_M
temperature: 0
seed: 42
top_p: 1.0
top_k: 1
num_predict: 150
""", encoding="utf-8")

    wizard = LLMWizard(
        config_dir=config_dir,
        audit_path=tmp_path / "audit.jsonl",
        max_interventions_per_run=2,
        cooldown_minutes=0,  # 取消冷卻方便測試
    )

    with patch("harness.llm_wizard.requests.post") as mock_post:
        mock_post.return_value.json.return_value = {"response": "test intervention"}
        mock_post.return_value.raise_for_status = MagicMock()

        # 前 2 次 OK
        r1 = wizard.generate_intervention("P01", "STRESS_FRUSTRATION", 60000, "phase 1", "text", "", [], now_ms=0)
        r2 = wizard.generate_intervention("P01", "STRESS_FRUSTRATION", 60000, "phase 1", "text", "", [], now_ms=1000)
        # 第 3 次該被擋
        r3 = wizard.generate_intervention("P01", "STRESS_FRUSTRATION", 60000, "phase 1", "text", "", [], now_ms=2000)

        assert r1 is not None
        assert r2 is not None
        assert r3 is None


def test_wizard_enforces_cooldown(tmp_path):
    """冷卻時間內第二次呼叫應 return None"""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "wizard_system_prompt.md").write_text("test", encoding="utf-8")
    (config_dir / "reproducibility_lock.yaml").write_text("""
model: qwen2.5:7b-instruct-q4_K_M
temperature: 0
seed: 42
top_p: 1.0
top_k: 1
num_predict: 150
""", encoding="utf-8")

    wizard = LLMWizard(
        config_dir=config_dir,
        audit_path=tmp_path / "audit.jsonl",
        max_interventions_per_run=10,
        cooldown_minutes=5,
    )

    with patch("harness.llm_wizard.requests.post") as mock_post:
        mock_post.return_value.json.return_value = {"response": "test"}
        mock_post.return_value.raise_for_status = MagicMock()

        r1 = wizard.generate_intervention("P01", "STRESS_FRUSTRATION", 60000, "phase 1", "text", "", [], now_ms=0)
        # 1 分鐘後第二次(冷卻 5 分鐘,該被擋)
        r2 = wizard.generate_intervention("P01", "STRESS_FRUSTRATION", 60000, "phase 1", "text", "", [], now_ms=60000)
        # 6 分鐘後第三次(超過冷卻,該通過)
        r3 = wizard.generate_intervention("P01", "STRESS_FRUSTRATION", 60000, "phase 1", "text", "", [], now_ms=360000)

        assert r1 is not None
        assert r2 is None
        assert r3 is not None


def test_wizard_writes_audit_trail(tmp_path):
    """每次成功呼叫應寫完整 input/output 到 audit.jsonl"""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "wizard_system_prompt.md").write_text("system prompt content", encoding="utf-8")
    (config_dir / "reproducibility_lock.yaml").write_text("""
model: qwen2.5:7b-instruct-q4_K_M
temperature: 0
seed: 42
top_p: 1.0
top_k: 1
num_predict: 150
""", encoding="utf-8")

    audit_path = tmp_path / "audit.jsonl"
    wizard = LLMWizard(config_dir=config_dir, audit_path=audit_path,
                       max_interventions_per_run=3, cooldown_minutes=0)

    with patch("harness.llm_wizard.requests.post") as mock_post:
        mock_post.return_value.json.return_value = {"response": "intervention X"}
        mock_post.return_value.raise_for_status = MagicMock()

        wizard.generate_intervention("P01", "STRESS_FRUSTRATION", 60000, "phase 1", "text", "events", [], now_ms=0)

    with open(audit_path, "r", encoding="utf-8") as f:
        audit_line = json.loads(f.readline())

    assert "input_prompt_full" in audit_line
    assert "output_full" in audit_line
    assert "system prompt content" in audit_line["input_prompt_full"]
    assert audit_line["output_full"] == "intervention X"
```

- [ ] **Step 2:跑測試確認 fail**

```bash
python -m pytest tests/test_llm_wizard.py -v
```

- [ ] **Step 3:Implement llm_wizard.py**

寫入 `walkthrough_protocol/harness/llm_wizard.py`:
```python
"""LLM Wizard:Ollama API 呼叫,介入提示生成。

職責:
1. Load system prompt + reproducibility config
2. Build user prompt from FSM state context
3. 執行頻率上限 + 冷卻
4. 呼叫 Ollama HTTP API(deterministic settings)
5. 寫完整 audit trail
"""
import json
import yaml
from pathlib import Path
from typing import Optional
import requests


class LLMWizard:
    OLLAMA_URL = "http://localhost:11434/api/generate"

    def __init__(self, config_dir: Path, audit_path: Path,
                 max_interventions_per_run: int = 3,
                 cooldown_minutes: int = 5):
        self.config_dir = Path(config_dir)
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)

        # Load system prompt
        self.system_prompt = (self.config_dir / "wizard_system_prompt.md").read_text(encoding="utf-8")

        # Load reproducibility config
        with open(self.config_dir / "reproducibility_lock.yaml", "r", encoding="utf-8") as f:
            self.repro_config = yaml.safe_load(f)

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
                              now_ms: int) -> Optional[dict]:
        """生成介入文字。若達頻率上限或冷卻中,return None。"""
        # 頻率檢查
        if self._intervention_count >= self.max_interventions:
            return None
        if (self._last_intervention_ms is not None
                and now_ms - self._last_intervention_ms < self.cooldown_ms):
            return None

        # Build user prompt
        prev_text = "\n".join(f"- {p}" for p in previous_interventions) if previous_interventions else "(無)"
        user_prompt = f"""當前 context:
- Active persona profile: {persona_description}
- 觸發 FSM state: {fsm_state}
- 在此 state 已 dwell: {dwell_ms} 毫秒
- Task phase: {task_phase}
- User current modality: {user_modality}
- Recent events: {recent_events}
- This run 前已介入過:
{prev_text}

依 system prompt constraints 生成介入。"""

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
        intervention_text = data["response"].strip()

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
            "output_full": intervention_text,
            "model": self.repro_config["model"],
            "prompt_version": self.repro_config["prompt_version"],
        }
        with open(self.audit_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(audit_entry, ensure_ascii=False) + "\n")

        return {
            "intervention_id": intervention_id,
            "intervention_text": intervention_text,
            "audit_ref": f"{self.audit_path.name}#L{self._intervention_counter}",
        }
```

- [ ] **Step 4:跑測試確認 pass**

```bash
python -m pytest tests/test_llm_wizard.py -v
```
預期:4 個測試全 pass。

- [ ] **Step 5:Commit**

```bash
git add walkthrough_protocol/harness/llm_wizard.py walkthrough_protocol/tests/test_llm_wizard.py
git commit -m "harness: 實作 LLMWizard(Ollama API + 頻率上限 + audit trail,TDD)"
```

---

## Task 8:LLM Interviewer 模組(5/20 PM,2 小時,TDD with mocked Ollama)

**Files:**
- Create: `walkthrough_protocol/harness/llm_interviewer.py`
- Create: `walkthrough_protocol/tests/test_llm_interviewer.py`

職責:讀 question_bank.json → 依序逐字派發題目 → 偵測 vague answer → 派 probe → 寫 chat audit。AI 只 dispatch,不 generate。

- [ ] **Step 1:寫失敗測試 - 基本題目派發**

寫入 `walkthrough_protocol/tests/test_llm_interviewer.py`:
```python
import json
from unittest.mock import patch, MagicMock
from pathlib import Path
from harness.llm_interviewer import LLMInterviewer


def _setup_config(tmp_path: Path):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "interviewer_system_prompt.md").write_text("test prompt", encoding="utf-8")
    (config_dir / "reproducibility_lock.yaml").write_text("""
model: qwen2.5:7b-instruct-q4_K_M
temperature: 0
seed: 42
top_p: 1.0
top_k: 1
num_predict: 150
""", encoding="utf-8")
    qbank = {
        "baseline": [
            {"id": "Q1", "main": "Q1 main 文字", "probe_1": "Q1 probe1", "probe_2": "Q1 probe2"},
            {"id": "Q2", "main": "Q2 main 文字", "probe_1": "Q2 probe1", "probe_2": "Q2 probe2"},
        ],
        "intervention_additional": [],
        "vague_detection_rules": {"no_verb": "rule", "no_specific": "rule"}
    }
    (config_dir / "question_bank.json").write_text(json.dumps(qbank, ensure_ascii=False), encoding="utf-8")
    return config_dir


def test_interviewer_dispatches_first_question(tmp_path):
    """初始化後第一個動作應派 Q1 main"""
    config_dir = _setup_config(tmp_path)
    audit_path = tmp_path / "interviewer_audit.jsonl"

    interviewer = LLMInterviewer(
        config_dir=config_dir,
        audit_path=audit_path,
        condition="baseline",
    )

    next_q = interviewer.get_next_question()
    assert next_q["action"] == "提問"
    assert next_q["question_id"] == "Q1"
    assert next_q["text"] == "Q1 main 文字"


def test_interviewer_progresses_on_good_answer(tmp_path):
    """User 答有動詞 + 具體 → 下一題"""
    config_dir = _setup_config(tmp_path)
    interviewer = LLMInterviewer(config_dir=config_dir,
                                  audit_path=tmp_path / "audit.jsonl",
                                  condition="baseline")
    interviewer.get_next_question()  # Q1

    # Mock LLM 判定為「下一題」
    with patch("harness.llm_interviewer.requests.post") as mock_post:
        mock_post.return_value.json.return_value = {
            "response": json.dumps({"action": "下一題", "question_id": "Q2"})
        }
        mock_post.return_value.raise_for_status = MagicMock()

        next_q = interviewer.record_answer_and_decide("我打了 enter 然後 cursor 移到 #")

    assert next_q["question_id"] == "Q2"
    assert next_q["text"] == "Q2 main 文字"


def test_interviewer_triggers_probe_on_vague(tmp_path):
    """User 答含糊 → 觸發 probe"""
    config_dir = _setup_config(tmp_path)
    interviewer = LLMInterviewer(config_dir=config_dir,
                                  audit_path=tmp_path / "audit.jsonl",
                                  condition="baseline")
    interviewer.get_next_question()  # Q1

    with patch("harness.llm_interviewer.requests.post") as mock_post:
        mock_post.return_value.json.return_value = {
            "response": json.dumps({"action": "追問", "question_id": "Q1_probe1"})
        }
        mock_post.return_value.raise_for_status = MagicMock()

        next_q = interviewer.record_answer_and_decide("不知道")

    assert next_q["action"] == "追問"
    assert next_q["text"] == "Q1 probe1"


def test_interviewer_marks_vague_after_probe_2_fail(tmp_path):
    """連續 2 次 probe 都 fail → 標 [VAGUE_ANSWER] 進下一題"""
    config_dir = _setup_config(tmp_path)
    interviewer = LLMInterviewer(config_dir=config_dir,
                                  audit_path=tmp_path / "audit.jsonl",
                                  condition="baseline")
    interviewer.get_next_question()

    with patch("harness.llm_interviewer.requests.post") as mock_post:
        # 第一次答含糊
        mock_post.return_value.json.return_value = {
            "response": json.dumps({"action": "追問", "question_id": "Q1_probe1"})
        }
        mock_post.return_value.raise_for_status = MagicMock()
        interviewer.record_answer_and_decide("不知道")

        # Probe 1 仍含糊
        mock_post.return_value.json.return_value = {
            "response": json.dumps({"action": "追問", "question_id": "Q1_probe2"})
        }
        interviewer.record_answer_and_decide("沒印象")

        # Probe 2 仍含糊 → 應該進下一題並 mark vague
        mock_post.return_value.json.return_value = {
            "response": json.dumps({"action": "下一題", "question_id": "Q2"})
        }
        next_q = interviewer.record_answer_and_decide("真的不知道")

    assert next_q["question_id"] == "Q2"
    # 檢查 audit 有 [VAGUE_ANSWER] 標記
    with open(tmp_path / "audit.jsonl", "r", encoding="utf-8") as f:
        audit_lines = [json.loads(l) for l in f]
    assert any("[VAGUE_ANSWER]" in str(line) for line in audit_lines)


def test_interviewer_writes_full_chat_log(tmp_path):
    """每個 Q/A pair 應寫入 audit"""
    config_dir = _setup_config(tmp_path)
    audit_path = tmp_path / "audit.jsonl"
    interviewer = LLMInterviewer(config_dir=config_dir,
                                  audit_path=audit_path,
                                  condition="baseline")
    interviewer.get_next_question()

    with patch("harness.llm_interviewer.requests.post") as mock_post:
        mock_post.return_value.json.return_value = {
            "response": json.dumps({"action": "下一題", "question_id": "Q2"})
        }
        mock_post.return_value.raise_for_status = MagicMock()
        interviewer.record_answer_and_decide("我打了 enter")

    with open(audit_path, "r", encoding="utf-8") as f:
        lines = [json.loads(l) for l in f]
    # 應有 Q1 提問 + user 答案 + LLM decision + Q2 提問
    assert len(lines) >= 3
```

- [ ] **Step 2:跑測試確認 fail**

```bash
python -m pytest tests/test_llm_interviewer.py -v
```

- [ ] **Step 3:Implement llm_interviewer.py**

寫入 `walkthrough_protocol/harness/llm_interviewer.py`:
```python
"""LLM Interviewer:訪談主持系統。

職責:
1. Load question_bank.json
2. 依序派發 main question(逐字)
3. 接收 user 答案 → call LLM 判定 vague → dispatch probe 或下一題
4. Probe 2 仍 vague → mark [VAGUE_ANSWER] 進下一題
5. 全程寫 chat audit
"""
import json
import yaml
from pathlib import Path
from typing import Optional
import requests


class LLMInterviewer:
    OLLAMA_URL = "http://localhost:11434/api/generate"

    def __init__(self, config_dir: Path, audit_path: Path, condition: str):
        self.config_dir = Path(config_dir)
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)

        self.system_prompt = (self.config_dir / "interviewer_system_prompt.md").read_text(encoding="utf-8")
        with open(self.config_dir / "reproducibility_lock.yaml", "r", encoding="utf-8") as f:
            self.repro_config = yaml.safe_load(f)

        with open(self.config_dir / "question_bank.json", "r", encoding="utf-8") as f:
            self.qbank = json.load(f)

        # 依 condition 組合題目
        questions = list(self.qbank["baseline"])
        if condition == "intervention":
            questions.extend(self.qbank["intervention_additional"])
        self.questions = {q["id"]: q for q in questions}
        self.question_order = [q["id"] for q in questions]

        # State
        self.current_qid_idx = 0
        self.current_probe_level = 0  # 0 = main, 1 = probe_1, 2 = probe_2
        self.vague_count_current_q = 0
        self._intervention_index = 1  # 用於 Q5/Q8/Q9 文字內 #N 替換

    def _write_audit(self, entry: dict) -> None:
        with open(self.audit_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def get_next_question(self) -> Optional[dict]:
        """取得當前該問的題目(初始 = Q1 main)。"""
        if self.current_qid_idx >= len(self.question_order):
            self._write_audit({"action": "結束"})
            return {"action": "結束", "question_id": None, "text": None}

        qid = self.question_order[self.current_qid_idx]
        q = self.questions[qid]

        if self.current_probe_level == 0:
            text = q["main"]
            action = "提問"
        elif self.current_probe_level == 1:
            text = q.get("probe_1", "[NO_PROBE_1]")
            action = "追問"
            qid = f"{qid}_probe1"
        else:
            text = q.get("probe_2", "[NO_PROBE_2]")
            action = "追問"
            qid = f"{qid}_probe2"

        self._write_audit({"action": action, "question_id": qid, "text": text})
        return {"action": action, "question_id": qid, "text": text}

    def record_answer_and_decide(self, answer: str) -> Optional[dict]:
        """記錄 user 答案 → 呼叫 LLM 判定 → 派下一題或 probe。"""
        # 記錄答案
        current_qid = self.question_order[self.current_qid_idx]
        self._write_audit({"role": "user", "answer": answer, "for_question": current_qid})

        # 呼叫 LLM 判定
        user_prompt = f"""使用者剛剛對問題「{self.questions[current_qid]['main']}」的回答:
「{answer}」

判斷:這個回答是否含糊?(無動詞 / 無具體時間戳或具體動作描述 = 含糊)

若不含糊 → 進下一題,輸出:{{"action": "下一題", "question_id": "下一題 id"}}
若含糊且當前 probe level < 2 → 追問,輸出:{{"action": "追問", "question_id": "當前題 _probe{{level+1}}"}}
若含糊且 probe level 已 2 → 進下一題並標 vague,輸出:{{"action": "下一題", "question_id": "下一題 id"}}

當前狀態:
- 當前題 id: {current_qid}
- 當前 probe level: {self.current_probe_level}
- 下一題 id: {self.question_order[self.current_qid_idx + 1] if self.current_qid_idx + 1 < len(self.question_order) else "結束"}

只輸出 JSON object,不加其他文字。"""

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
        decision = json.loads(response.json()["response"])

        self._write_audit({"role": "llm_decision", "decision": decision})

        # 處理 decision
        if decision["action"] == "追問":
            self.current_probe_level += 1
            self.vague_count_current_q += 1
            return self.get_next_question()
        elif decision["action"] == "下一題":
            # 若 probe level 已 2 還進下一題,標 vague
            if self.current_probe_level >= 2:
                self._write_audit({
                    "role": "system", "marker": "[VAGUE_ANSWER]",
                    "question_id": current_qid
                })
            self.current_qid_idx += 1
            self.current_probe_level = 0
            self.vague_count_current_q = 0
            return self.get_next_question()
        else:  # 結束
            self._write_audit({"action": "結束"})
            return {"action": "結束", "question_id": None, "text": None}
```

- [ ] **Step 4:跑測試確認 pass**

```bash
python -m pytest tests/test_llm_interviewer.py -v
```
預期:5 個測試全 pass。

- [ ] **Step 5:Commit**

```bash
git add walkthrough_protocol/harness/llm_interviewer.py walkthrough_protocol/tests/test_llm_interviewer.py
git commit -m "harness: 實作 LLMInterviewer(JSON dispatch + vague detection,TDD)"
```

---

## Task 9:Main 整合 + Smoke Test(5/20 PM,2 小時)

**Files:**
- Create: `walkthrough_protocol/harness/main.py`
- Create: `walkthrough_protocol/run_walkthrough.py`(entry point script)

職責:串接所有元件。Window review timer 每 30 秒檢查內容成長(觸發 STRESS_FAILURE),每 1 秒 flush keystroke burst,介入觸發後通知 task_interface 顯示。

- [ ] **Step 1:Implement main.py**

寫入 `walkthrough_protocol/harness/main.py`:
```python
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
        self._stop_loop = True
        self.logger.close()
        # 啟動訪談(換 console mode 簡化,完整版可開另一個視窗)
        print(f"\n=== 走查 {self.run_id} 結束。啟動訪談... ===\n")
        interviewer = LLMInterviewer(
            config_dir=self.config_dir,
            audit_path=self.run_dir / "llm_interviewer_audit.jsonl",
            condition=self.condition,
        )
        q = interviewer.get_next_question()
        while q["action"] != "結束":
            print(f"\n[{q['action']}] {q['text']}")
            answer = input("> ")
            q = interviewer.record_answer_and_decide(answer)
        print("=== 訪談結束 ===")

    def run(self):
        self._stop_loop = False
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
        self.ui.run()
```

- [ ] **Step 2:寫 entry point script**

寫入 `walkthrough_protocol/run_walkthrough.py`:
```python
"""走查 run 啟動腳本。

用法:python run_walkthrough.py <run_id> <persona> <condition>
範例:python run_walkthrough.py run_P01_baseline_2026-05-21 P01 baseline
"""
import sys
from pathlib import Path
from harness.main import WalkthroughRun


def main():
    if len(sys.argv) != 4:
        print("Usage: python run_walkthrough.py <run_id> <persona> <condition>")
        print("Example: python run_walkthrough.py run_P01_baseline_2026-05-21 P01 baseline")
        sys.exit(1)

    run_id, persona, condition = sys.argv[1], sys.argv[2], sys.argv[3]
    assert persona in ("P01", "P02"), f"persona must be P01 or P02, got {persona}"
    assert condition in ("baseline", "intervention"), f"condition invalid: {condition}"

    base = Path(__file__).parent
    run_dir = base / "runs" / run_id
    config_dir = base / "harness" / "config"

    run = WalkthroughRun(
        run_id=run_id,
        persona=persona,
        condition=condition,
        run_dir=run_dir,
        config_dir=config_dir,
    )
    run.run()


if __name__ == "__main__":
    main()
```

- [ ] **Step 3:跑 15 分鐘 smoke test**

```bash
cd /Users/stella_jheng/Documents/MIPR2026/walkthrough_protocol
source .venv/bin/activate
mkdir -p runs
python run_walkthrough.py run_smoketest_2026-05-20 P01 intervention
```

**手動測試清單**:
- [ ] UI 啟動,banner 顯示 P01 + intervention
- [ ] 打字後 console 無 error
- [ ] 等 4 秒不打字後再打第一個字 → 應該有 hesitation 觸發
- [ ] 5 分鐘內反覆打+刪 5 字以上 → 應觸發 type_then_cancel(觀察 emotion signals)
- [ ] 一段時間 idle 後內容沒成長 → 應該觸發 STRESS_FAILURE,後續有機會 STRESS_FRUSTRATION
- [ ] STRESS_FRUSTRATION 觸發後 wizard 該 call Ollama → 看到頂部橙色介入提示
- [ ] 點「結束 run」→ 進訪談 mode,console 出題依序回答
- [ ] 全部結束後:檢查 `runs/run_smoketest_2026-05-20/` 有 walkthrough_log.csv + walkthrough_log.jsonl + llm_wizard_audit.jsonl + llm_interviewer_audit.jsonl

驗證日誌完整性:
```bash
cd runs/run_smoketest_2026-05-20
wc -l walkthrough_log.csv walkthrough_log.jsonl llm_wizard_audit.jsonl llm_interviewer_audit.jsonl
```
預期:每個檔案至少有幾 row。

- [ ] **Step 4:Debug + 修補(若 smoke test fail)**

常見問題排查:
- UI 不顯示 → tkinter 安裝問題,`brew install python-tk@3.11`
- Ollama 呼叫 fail → 確認 `brew services list` 看 ollama 是 running
- Keystroke 沒抓到 → tkinter Text widget 的 `<KeyPress>` 綁定問題
- FSM 不轉移 → 檢查 puzzle_vars 與測試門檻是否一致

- [ ] **Step 5:Commit**

```bash
git add walkthrough_protocol/harness/main.py walkthrough_protocol/run_walkthrough.py
git commit -m "harness: 整合 main 與 entry point + 15 分鐘 smoke test 通過"
```

---

## Task 10:RQ2 Verification Script(5/23 用,可延後到 5/20 EOD 寫)

**Files:**
- Create: `walkthrough_protocol/verify_rq2.py`

職責:讀所有 runs 的日誌 → 自動驗證 RQ2 三標準 → 輸出 rq2_verification_aggregate.md。

- [ ] **Step 1:Implement verify_rq2.py**

寫入 `walkthrough_protocol/verify_rq2.py`:
```python
"""RQ2 三標準自動驗證 script(V2-4c)。

Standard A: LCS 100% 文件化處置
Standard B: FSM 14 轉移 per-persona 加總全覆蓋
Standard C: 7 觀測欄位 per-persona 加總全非空

輸入:walkthrough_protocol/runs/ 下所有 run 資料夾
輸出:walkthrough_protocol/runs/rq2_verification_aggregate.md
"""
import json
import csv
from pathlib import Path
from collections import defaultdict


# 14 條 FSM 轉移(來自 paper §3.5)
EXPECTED_TRANSITIONS = {
    ("BASELINE", "STRESS_HESITATION"),
    ("STRESS_HESITATION", "BASELINE"),
    ("STRESS_HESITATION", "STRESS_FAILURE"),
    ("BASELINE", "STRESS_FAILURE"),
    ("STRESS_FAILURE", "BASELINE"),
    ("STRESS_FAILURE", "STRESS_FRUSTRATION"),
    ("STRESS_FRUSTRATION", "STRESS_REJECTION"),
    ("STRESS_FRUSTRATION", "AMUSEMENT_SUCCESS"),
    ("STRESS_REJECTION", "BASELINE"),
    ("STRESS_REJECTION", "STRESS_FAILURE"),
    ("BASELINE", "ACTIVE_OBSERVATION"),
    ("ACTIVE_OBSERVATION", "BASELINE"),
    ("BASELINE", "AMUSEMENT_SUCCESS"),
    ("AMUSEMENT_SUCCESS", "BASELINE"),
}

# 7 觀測欄位(V2-4a)
EXPECTED_OBS_COLS = {
    "subtle_indicator_visible_ms",
    "intervention_hint_shown_at_ms",
    "user_response_to_hint",
    "reference_browse_count",
    "reference_browse_diversity",
    "subsequent_task_outcome",
    "time_to_recovery_ms",
}


def main():
    runs_dir = Path(__file__).parent / "runs"

    # 蒐集每個 persona 的 transitions + 觀測欄位
    per_persona_transitions = defaultdict(set)
    per_persona_obs_cols = defaultdict(set)
    lcs_total = 0
    lcs_documented = 0

    for run_dir in runs_dir.iterdir():
        if not run_dir.is_dir():
            continue
        if not run_dir.name.startswith("run_"):
            continue

        # 從 run_id 推 persona
        if "P01" in run_dir.name:
            persona = "P01"
        elif "P02" in run_dir.name:
            persona = "P02"
        else:
            continue

        # 讀 walkthrough_log.jsonl
        log_path = run_dir / "walkthrough_log.jsonl"
        if not log_path.exists():
            continue
        with open(log_path, "r", encoding="utf-8") as f:
            for line in f:
                event = json.loads(line)
                # FSM transitions
                if event.get("event_type") == "fsm_transition":
                    per_persona_transitions[persona].add(
                        (event["state_from"], event["state_to"])
                    )
                # 觀測欄位非空
                for col in EXPECTED_OBS_COLS:
                    if event.get(col) is not None:
                        per_persona_obs_cols[persona].add(col)

        # 讀 lcs.jsonl
        lcs_path = run_dir / "lcs.jsonl"
        if lcs_path.exists():
            with open(lcs_path, "r", encoding="utf-8") as f:
                for line in f:
                    entry = json.loads(line)
                    lcs_total += 1
                    if entry.get("resolution_method"):
                        lcs_documented += 1

    # 標準 A
    standard_a = (lcs_total == 0) or (lcs_documented == lcs_total)
    # 標準 B
    p01_missing = EXPECTED_TRANSITIONS - per_persona_transitions["P01"]
    p02_missing = EXPECTED_TRANSITIONS - per_persona_transitions["P02"]
    standard_b = len(p01_missing) == 0 and len(p02_missing) == 0
    # 標準 C
    p01_missing_cols = EXPECTED_OBS_COLS - per_persona_obs_cols["P01"]
    p02_missing_cols = EXPECTED_OBS_COLS - per_persona_obs_cols["P02"]
    standard_c = len(p01_missing_cols) == 0 and len(p02_missing_cols) == 0

    # 輸出 report
    report = f"""# RQ2 三標準 Verification Report

Generated: auto by verify_rq2.py

## Standard A: LCS 100% 文件化處置

- 總 LCS entries: {lcs_total}
- 已文件化處置: {lcs_documented}
- **Pass: {standard_a}**

## Standard B: FSM 14 轉移 per-persona 加總全覆蓋

- P01 覆蓋: {len(per_persona_transitions["P01"])} / 14
- P01 缺少: {sorted(p01_missing) if p01_missing else "(無)"}
- P02 覆蓋: {len(per_persona_transitions["P02"])} / 14
- P02 缺少: {sorted(p02_missing) if p02_missing else "(無)"}
- **Pass: {standard_b}**

## Standard C: 7 觀測欄位 per-persona 加總全非空

- P01 覆蓋: {len(per_persona_obs_cols["P01"])} / 7
- P01 缺少: {sorted(p01_missing_cols) if p01_missing_cols else "(無)"}
- P02 覆蓋: {len(per_persona_obs_cols["P02"])} / 7
- P02 缺少: {sorted(p02_missing_cols) if p02_missing_cols else "(無)"}
- **Pass: {standard_c}**

## 結論

- A: {"✓" if standard_a else "✗"}
- B: {"✓" if standard_b else "✗"}
- C: {"✓" if standard_c else "✗"}

任何 fail 的標準寫進 §3.6 LCS emergent 或 §5.5 limitations。
"""
    report_path = runs_dir / "rq2_verification_aggregate.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"Report written to {report_path}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2:Commit**

```bash
git add walkthrough_protocol/verify_rq2.py
git commit -m "harness: 實作 RQ2 三標準自動驗證 script"
```

---

## 完成檢查清單(5/20 EOD)

執行框架建構完成的判定:

- [ ] Task 0-9 全部完成,每個都有 commit
- [ ] `python -m pytest tests/` 全綠
- [ ] 15 分鐘 smoke test 通過(Task 9 Step 3)
- [ ] `walkthrough_protocol/runs/run_smoketest_2026-05-20/` 有 4 個日誌檔
- [ ] Push 到 GitHub:`git push origin main`

完成後即可進 5/21 P01 走查日。

---

## Self-review

**Spec coverage 對照 design doc:**

| Design 區塊 | 對應 task |
|---|---|
| V1 整體架構 | Task 0(目錄)+ Task 9(整合) |
| V2-1a/b Run 順序與排程 | run_walkthrough.py CLI 參數支援 |
| V2-1c Persona switching | Task 5 task_interface banner ambient marker |
| V2-2a Wizard prompt | Task 2 寫入 + Task 7 載入使用 |
| V2-2b 觸發分級 | Task 9 main loop:STRESS_FRUSTRATION 為主觸發 |
| V2-2c Persona-blind | Task 7 user_prompt 傳入 persona 但 system prompt 不變 |
| V2-2d Reproducibility lock | Task 1 + Task 7 載入 yaml |
| V2-3a/b/c Interview | Task 8 LLMInterviewer + Task 2 question_bank |
| V2-3d Recording | Task 8 audit.jsonl 自動寫 |
| V2-4a Log schema | Task 3 Logger CSV_FIELDS |
| V2-4b Per-event row | Task 3-9 各模組寫 event |
| V2-4c RQ2 verification | Task 10 verify_rq2.py |
| V2-5a STRESS 偵測 | Task 6 FSMObserver |
| V2-5b 情緒訊號 | Task 4 EventCapture |
| V2-5c 同一門檻 | Task 2 puzzle_vars (no persona-conditional override) |
| V2-5e 三層防呆 | Task 7 頻率上限 + Task 6 anomalous_transition |
| V2-6a/b/c 升級機制 | (manual,5/21 走查時執行,plan 不涵蓋 code 實作) |
| V2-6d/e 文件化 | escalation_log.md schema 已在 design doc 鎖定 |

**Placeholder 掃描:**
- 無 TBD / TODO / 待填
- 每個 task 都有具體 code 區塊 + 期望輸出

**Type consistency:**
- `FSMState` enum 一致使用 across fsm_observer.py / main.py / verify_rq2.py
- `intervention_id` 命名 (`int_{n}`) 在 wizard / fsm_observer / logger 一致
- `puzzle_vars` dict 路徑 (`config/puzzle_vars_default.yaml`) 在 main / Task 2 一致

**有沒有遺漏的 spec 區塊?**
- V2-3f Cross-condition synthesis interview(5/23 跨 4 條 run 的總訪談)— Plan 沒實作 code,因為它是 manual 操作。可在 5/23 用 LLMInterviewer 加上自製 question bank 跑。記入 5/23 task 而非 harness build plan。
- V2-6 升級機制(走查中觸發停下評估)— 同樣是 manual 流程,不在 harness build code 範圍。
