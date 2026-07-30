# 快照 vs 目前開發版的差異

[English version](CHANGES_SINCE_PAPER.md)

本打包內的程式碼固定在開發用版本控制系統的 **`e3567ed` (2026-05-21)** 修訂 —
論文投稿時的狀態。該版本控制系統之後又累積 **34 次修訂**（至 2026-07-13），
主要為 Phase 2 遠端部署所需的改動。

**本打包即為對外釋出的完整物件**，不隨附版本控制歷史（見 README「資料保護」一節）。
本檔的作用，是在沒有版本歷史可查的前提下，主動揭露「投稿後這份程式碼還改了什麼、
哪些改動與論文 Table II 不符」，使審查者能判斷這些後續開發是否影響論文宣稱。

---

## 1. 論文核心宣稱：未變動

以下經 diff 逐項確認，快照與 HEAD **完全一致**：

- **FSM 定義**：`FSMState` 八狀態列舉、`CANONICAL_TRANSITIONS` 十四條轉移
  （`fsm_observer.py` L20-66 逐字相同）。論文 Fig 2 的分類架構在後續開發中未被更動。
- **8 個 puzzle variables**（Table II B）：`hint_delay_ms`、`hesitation_threshold_ms`、
  `reference_browse_threshold_count`、`frustration_repeat_threshold`、
  `ai_intervention_enabled`、`intervention_timing_phase`、`intervention_modality`、
  `intervention_acceptance_threshold` — 值全數未變。
- **Wizard rate-limiting**（Table II C）：`max_interventions_per_run: 3`、
  `intervention_cooldown_minutes: 5` — 未變。
- **走查原始日誌**：`runs/` 下四場 run 的 CSV/JSONL 自 2026-05-19 寫入後未再修改。

---

## 2. 有變動、且與論文 Table II 不符的項目

### 2.1 LLM 供應商遷移（2026-06-05, commit `c5d3cdc`）

| `reproducibility_lock.yaml` | 本快照（= 論文 Table II） | 目前 HEAD |
|---|---|---|
| `model` | `qwen2.5:14b-instruct-q4_K_M`（本機 Ollama） | `llama-3.3-70b-versatile`（Groq API） |
| `num_predict` / `max_tokens` | `num_predict: 150` | `max_tokens: 150` |
| `top_k` | `1` | 已移除 |
| `temperature` / `seed` / `top_p` | `0` / `42` / `1.0` | 同左（未變） |
| `prompt_version` | `v1.0` | `v1.1` |
| `smoke_test_pass` | `true`（對 qwen2.5:14b 驗證） | `NEEDS_REVALIDATION` |

**原因**：Phase 2 需無人值守的遠端部署，本機 Ollama（M1 16 GB 上跑 14B 會 swap）
不可行，故改用 Groq API。

**對論文的影響**：無。論文 §IV 的四場走查於 2026-05-19 執行，當時使用的即為
qwen2.5:14b，也就是本快照的設定。HEAD 的 lock 檔已自行標註 smoke test 對新模型
`NEEDS_REVALIDATION`，尚未重跑。

### 2.2 FAILURE 偵測窗縮短（2026-06-05, commit `68fd868`）

| `puzzle_vars_default.yaml` | 本快照（= 論文 Table II D） | 目前 HEAD |
|---|---|---|
| `failure_window_review_seconds` | `300` | `180` |

**原因**（該 commit 的 changelog 原文）：5 分鐘偵測窗對 45 分鐘任務偏慢；
3 分鐘仍有足夠樣本判斷 stuck episode 且介入更及時。

**對論文的影響**：無。論文 Table II 記載的 300 即為走查當時的實際值。
這項變更本身可視為論文 §V-A 所預告的 threshold 敏感度調整方向之一。

---

## 3. 其他新增（不影響論文宣稱）

- **斷線復原**（commits `56f0f2e` / `89f6adf` / `fc3a059`, 2026-07）：
  新增 `FSMObserver.shift_time()`，使離線期間不被計入 dwell / hesitation 窗；
  另修復重連後 notes 遺失、訪談卡在 Q1 等問題。皆為 Phase 2 真人遠端受試所需，
  Phase 1 走查為本機同場執行，無此情境。
- **Supabase 持久化**（`harness/supabase_client.py`）：Phase 2 多場次資料收集。
- **行動裝置 UI**、**participant code 流程**、**persona 自評 modal**、
  `browser_tracker.js`：Phase 2 web 平台功能。
- `ai_participant.py`、`interview_driver.py`、`dump_supabase.py`、
  `regenerate_intervention.py`：Phase 2 運維腳本，未包含於本打包。

---

## 4. 若要重現論文條件

直接使用本打包的 `walkthrough_protocol/` 即可 — 其內容即為 `e3567ed` 修訂的完整檔案樹，
毋須取得版本控制系統存取權。

未納入：`.env`（憑證）、`.venv/` 與 `node_modules/`（依賴，由 `requirements.txt`
與 `package.json` 重建）、以及 `tests/` 目錄。另有一支腳本不同 — `verify_rq2.py`
的報表輸出已修正（見 README，不影響任何判定結果）。

執行步驟見 README「如何驗證」。
