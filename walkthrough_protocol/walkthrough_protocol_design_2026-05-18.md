---
title: 走查 protocol 設計 + §3 方法可行性驗證
date: 2026-05-18
status: Brainstorming 完成,待 user 審稿與交棒 implementation plan
scope: SC02-EC two-phase cognitive task,P01 與 P02 各 baseline 與介入兩條,共 4 條走查
links:
  - ../v4/session_handoff_2026-05-18.md
  - ../v4/IEEE_attribute_reference.md
  - ../v4/IEEE_paper_draft_2026-05-06.md
---

# 走查 protocol 設計 + §3 方法可行性驗證

## 目錄

- [V0:目的與範圍](#v0目的與範圍)
- [V1:整體架構](#v1整體架構)
- [V2-1:Run 順序 + persona switching](#v2-1run-順序--persona-switching)
- [V2-2:LLM Wizard prompt template](#v2-2llm-wizard-prompt-template)
- [V2-3:Interview protocol(AI Interviewer)](#v2-3interview-protocolai-interviewer)
- [V2-4:日誌格式 + 執行框架建構排程](#v2-4日誌格式--執行框架建構排程)
- [V2-5:STRESS 狀態偵測精確度](#v2-5stress-狀態偵測精確度)
- [V2-6:§3 修補的升級機制](#v2-6§3-修補的升級機制)
- [V3:自我審查 notes](#v3自我審查-notes)
- [V4:檔案結構快覽](#v4檔案結構快覽)
- [V5:5/19-5/24 整合 timeline](#v55195-24-整合-timeline)

---

## V0:目的與範圍

**主要目的(混合,以資料為主)**:
1. 蒐集 §4 結果章節所需的素材(走查軌跡 / 事件計數 / 介入反應)
2. 驗證 §3 方法內部一致性(RQ2 三標準 A / B / C 全 pass)
3. 若走查中發現 §3 重大漏洞,允許停下修補(V2-6 升級機制)

**WESAD 立場(已鎖定)**:
- WESAD 只在設計時(人物誌錨定)與寫作時(§4.1 / §5.2 對照論述)出現
- 走查 runtime 完全不涉及 WESAD,**不戴心率感測器**
- Paper 核心命題「不依賴生理訊號」守住,寫作層用 hedging 語氣保護(V2-5d)

**範圍**:
- 4 條走查:P01 baseline / P01 介入 / P02 baseline / P02 介入
- 場景:SC02-EC two-phase cognitive task「對遠端工作者而言,最重要的環境訊號是什麼?」
- 執行者:設計師 single-handed(扮演人物誌)
- 時程:5/21-5/22 走查 / 5/23 合成 / 5/24 first draft

---

## V1:整體架構

### V1-1:執行框架架構圖

```
┌─────────────────────────────────────────────────────────────────┐
│                    執行框架(harness,Python)                    │
│                                                                  │
│   ┌──────────────────┐         ┌──────────────────────────┐    │
│   │  任務介面        │ ←──→    │   事件擷取層              │    │
│   │   (.md 編輯器 +  │         │  鍵盤敲擊時間戳            │    │
│   │   側邊面板)      │         │  檔案差異每 30 秒          │    │
│   │  Phase 1 發散    │         │  User 主動 declare        │    │
│   │  Phase 2 聚斂    │         │    (模態切換 / 開 ref)    │    │
│   └──────────────────┘         └────────────┬─────────────┘    │
│            ↑                                ↓                   │
│            │                    ┌──────────────────────────┐    │
│            │                    │   FSM 狀態觀察器          │    │
│            │                    │  讀事件流                  │    │
│            │                    │  更新 FSM 狀態             │    │
│            │                    │  觸發 E001-E007 規則       │    │
│            │                    └────────────┬─────────────┘    │
│            │                                 │                   │
│            │              ┌──────────────────┴──────────────┐   │
│            │              ↓                                 ↓   │
│            │   ┌────────────────────┐         ┌──────────────┐ │
│            └─── │  LLM Wizard       │         │   日誌器     │ │
│                │  (Qwen 2.5 7B)    │         │  CSV + JSONL│ │
│                │  STRESS_* 觸發    │         │  7 觀測欄位 │ │
│                │  輸入:狀態+階段+ │         │  puzzle_var │ │
│                │       模態+內容   │         │    snapshot │ │
│                │  輸出:1-3 句中文 │         └──────────────┘ │
│                │       介入文字    │                            │
│                └────────────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ↓(post-task)
                  ┌───────────────────────┐
                  │  AI Interviewer       │
                  │  (Qwen 2.5 7B)       │
                  │  半結構化 10 題       │
                  │  text chat 介面       │
                  └───────────────────────┘
```

### V1-2:三個核心設計決策

| 決策 | 鎖定值 | 理由 |
|---|---|---|
| 任務介面 | 簡易 markdown 編輯器 + 側邊面板,Python tkinter 自製 | 可自製、可 instrument、可錄製。3-4 小時 build |
| 執行框架自動化等級 | **半自動** — auto 擷取鍵盤敲擊 + 檔案差異;User 主動 declare 模態切換與開啟 reference(側邊面板按鈕) | 純 auto 偵測模態切換不可靠;全手動加重 cognitive load |
| FSM 狀態判定權威 | **執行框架純自動觸發,無 defer 按鈕** | 介入直接出現,user 反應(accept/ignore/modify + 後續 outcome)完整紀錄為 E007a/b/c 判定 input。給 defer 按鈕等於讓 user 篩選 intervention,selection bias 破壞 E007 觀察 |

### V1-3:False positive 處理(不靠 user defer)

兩個 fallback:
1. 執行框架內建「介入頻率上限」— 60 分鐘最多 3 次 intervention,避免連鎖誤觸
2. Post-walkthrough interview 階段 User 在 Q7 標註「intervention 觸發時機怪」→ 寫進 LCS emergent column

---

## V2-1:Run 順序 + persona switching

### V2-1a:Run 順序(persona-blocked)

| Day | Run | 條件 |
|---|---|---|
| 5/21 Wed | Run 1 | P01 baseline(無介入) |
| 5/21 Wed | Run 2 | P01 介入(`ai_intervention_enabled = TRUE`) |
| 5/22 Thu | Run 3 | P02 baseline |
| 5/22 Thu | Run 4 | P02 介入 |

**選擇 persona-blocked 而非 condition-blocked 或 counterbalanced 的理由**:
- 這是 RtD walkthrough 不是 empirical RCT,order confound 不在 RQ 範圍
- 走查資料是 process-level(state transitions / event timing / intervention reaction),不是 output content quality
- Task carryover 可被接受 — 若干擾觀察,進 §3.6 LCS emergent
- Persona switch 高成本是 single-designer 範式真實 constraint

### V2-1b:單日排程

```
Day 1 (5/21):
  09:00-10:00  Run 1: P01 baseline       (60 分鐘 task + log)
  10:00-10:15  Interview 1               (15 分鐘 AI Interviewer chat)
  10:15-10:45  Break(移除 cognitive set)
  10:45-11:45  Run 2: P01 介入            (60 分鐘)
  11:45-12:00  Interview 2
                                         → Day 1 total: ~3 小時

Day 2 (5/22):
  09:00-10:00  Run 3: P02 baseline
  10:00-10:15  Interview 3
  10:15-10:45  Break
  10:45-11:45  Run 4: P02 介入
  11:45-12:00  Interview 4
                                         → Day 2 total: ~3 小時

Day 3 (5/23):
  Cross-condition synthesis interview(30 分鐘)+ 日誌 → §4 資料提取
```

### V2-1c:Persona switching 機制(極簡版,零 user 端 ritual)

**保留**:
- Day-isolation 即機制(整天屬一個 persona,過夜認知重置)
- 執行框架 banner ambient marker — 介面 banner 顯示 active persona(系統狀態,非 user ritual。系統需要這個 flag 來 apply persona-conditional 規則)
- Post-hoc 行為簽名比對 — 走查後 script 自動跑,把該 run 日誌跟 persona profile 預期比對:

| Persona | 預期行為 signature | log-derived metric |
|---|---|---|
| P01(聚斂+低模糊容忍) | 低 strategy_diversity / 短 pre-expression dwell / 少 reference browse | `modality_switch_count ≤ 1` AND `mean_dwell_ms < 2000` AND `reference_browse_count ≤ 1` |
| P02(發散+高模糊容忍) | 高 strategy_diversity / 長 dwell / 多 reference browse | `modality_switch_count ≥ 2` AND `mean_dwell_ms ≥ 3000` AND `reference_browse_count ≥ 2` |

**Divergence 判定規則**:
- 若 P01 run 觀察到 P02-like signature → flag 為「out-of-profile signal」寫進 §3.6 LCS emergent column
- 若 P02 run 觀察到 P01-like signature → 同樣 flag
- 完全符合 profile → 日誌 marker `profile_match = TRUE`

**砍掉的(原因:主觀自評變因不可接受)**:
- ❌ Pre-day 1 分鐘 attribute 朗讀
- ❌ Post-run 「%% in character」自評
- ❌ 大聲讀 / 便利貼 / conduct rule 等 priming ritual

---

## V2-2:LLM Wizard prompt template

### V2-2a:Prompt skeleton(全中文,雙層)

**System prompt(固定,跨所有 4 走查 run 不變,無術語依賴 self-contained 版)**:

```
你的角色:你是一個智慧介入提示系統。當下有一位使用者正在進行思考任務,
你的工作是在使用者表現出特定卡住訊號時,給一段簡短的提示。

任務情境(SC02-EC):
- 使用者正在進行一個兩階段認知任務
- 主題:「對遠端工作者而言,最重要的環境訊號是什麼?」
- 第一階段(發散):列舉環境訊號,不設下限
- 第二階段(聚斂):挑 3 項並用文字說明選擇理由

你會收到以下狀態資訊:
- 使用者當前的狀態類別:STRESS_HESITATION(卡在開始)/ STRESS_FAILURE(內容停滯)
  / STRESS_FRUSTRATION(累積挫折)
- 使用者已在此狀態停留多久(毫秒)
- 任務目前在哪個階段
- 使用者當前使用的表達模態(文字 / 草圖 / 圖表)
- 使用者最近 3-5 個動作摘要
- 你之前已給過的提示(若有)

你的提示必須讓使用者有真實的選擇權:
- 真的可以拒絕(拒絕不會有任何負擔或壓力)
- 真的值得考慮(內容有實質的角度轉換,不是廢話資訊)

三項硬要求:
1. 可拒絕 — 語氣是建議性不是命令性。禁用「我建議」/「你應該」/「最好」。
   改用「試試」/「也許」/「換個角度看」。
2. 有實質角度轉換 — 不要告知資訊,要換角度看問題。
   錯誤示範:「環境訊號還包括聲音、氣味」(這是告知資訊)
   正確示範:「環境訊號也許不是 visible 的,而是 ambient 的」(這是換角度)
3. 模態同步 — 使用者當前用文字就用文字、用草圖就描述畫法、用圖表就描述節點關係。

輸出:1-3 句中文,只輸出提示文字本身,不要加任何前言或解釋。
```

**設計原則**:角色用「智慧介入提示系統」功能描述,不用「Wizard-of-Oz 走查中的 AI Wizard」術語標籤 — 避免 LLM 不認方法論術語導致行為偏離。每個 STRESS_X 類別後加白話注解,LLM 不認 state identifier 也能從注解推斷。

**User prompt(每次觸發變動)**:

```
當前 context:
- Active persona profile: {P01 全描述 / P02 全描述,from §3.2 reference doc}
- 觸發 FSM state: {STRESS_HESITATION / STRESS_FAILURE / STRESS_FRUSTRATION}
- 在此 state 已 dwell: {dwell_ms} 毫秒
- Task phase: {phase 1 / phase 2}
- User current modality: {text / sketch / diagram}
- Recent 3-5 events: {執行框架抓的 event log snippet}
- This run 前已介入過: {list,可空}

依 system prompt constraints 生成介入。
```

### V2-2b:Per-state 觸發分級

| 觸發 state | 「三分支彰顯」效益 | 觸發策略 |
|---|---|---|
| `STRESS_HESITATION` | 低(user 未投入,介入低 stake → 多 E007c-like 無 a/b 對比) | 觸發但不算 primary observation |
| `STRESS_FAILURE` | 中(user 卡內容,mid-stake → mixed) | 觸發,中等 weight |
| `STRESS_FRUSTRATION` | **高**(user 有情緒投入,high-stake → 三 branch 都可能) | **Primary 觸發點**,介入主力放這 |

→ 60 分鐘內 3 次 intervention cap 不變,但分配:理想 ≥2 次在 `STRESS_FRUSTRATION`,≤1 次在其他 state。

### V2-2c:Persona-blind(不變)

Wizard 4 條 run 用同一套邏輯,不看 active persona。User prompt 仍傳入 persona profile(讓 LLM 知道 context),但 system prompt 沒有 persona-conditional 指令。

理由:RQ1 要看「同一個 intervention 對不同 persona 的不同 reaction」,manipulation 必須 consistent。

### V2-2d:重現性鎖定(暫只鎖 model,其他建構時定)

```yaml
model: qwen2.5:7b-instruct-q4_K_M  # 已確認 M1 16GB 可順跑
prompt_version: v1.0                # 任何 prompt 修改 bump version + commit
```

其他參數(`temperature` / `seed` / `top_p` / `top_k` / `max_tokens`)在 5/19 中文流暢度 smoke test 後鎖定,寫入 `reproducibility_lock.yaml`。

預期最終鎖定值(待 5/19 驗證):
- `temperature: 0`(load-bearing,greedy decoding)
- `top_k: 1`(冗餘但 explicit)
- `top_p: 1.0`(冗餘但 explicit)
- `max_tokens: 150`(safety cap)

---

## V2-3:Interview protocol(AI Interviewer)

### V2-3a:時機

每條 run 結束後立即訪談(post-task,15 分鐘)。物理空間切換(離開 task 介面,坐到旁邊椅子),避免 cognitive carryover。

### V2-3b:模式 — AI Interviewer(Path B)

跟 Wizard 同棧:Qwen 2.5 7B Q4。text chat 介面,user 用打字回答。

**System prompt 鎖死,AI 不能自由生成 main question(無術語依賴 self-contained 版)**:

```
你的角色:你是訪談主持系統。你只能做兩件事:
1. 從預先鎖定的提問清單依序逐字提問(清單以 JSON 提供,有固定順序)
2. 從預先鎖定的追問清單選一個逐字追問(若使用者回答含糊)

絕對禁止:
- 自由生成新問題
- 加入「很有趣」/「告訴我更多」/「不錯」等任何評語
- 改寫提問清單裡的字句
- 對使用者答案做評論、解讀、或摘要

判斷使用者回答是否「含糊」的規則:
- 回答內無動詞 → 含糊
- 回答內無具體時間戳或具體動作描述 → 含糊
- 觸發含糊判定 → 從追問清單選對應的 follow-up probe 提問
- 仍含糊 → 標記 [VAGUE_ANSWER] 並進下一題

輸出格式:JSON
{
  "action": "提問" | "追問" | "下一題" | "結束",
  "question_id": "Q1" | "Q5_probe1" 等
}

每次輸出只有一個 JSON 物件,不加其他文字。
```

→ AI 變成「按腳本 dispatch 的中介」,不是「對話夥伴」。重現性 = 同 prompt + 同回答 → 必同下一題。

**設計原則**:角色用「訪談主持系統」功能描述,不用「Interviewer」術語標籤。含糊判定規則寫得 explicit(無動詞 / 無具體時間戳)讓 LLM 不靠直覺判斷。JSON keys 保留英文(技術慣例,LLM 用 JSON 時 keys 不翻)。

### V2-3c:Question 腳本(verbatim,全 artifact-pointing)

**Baseline run 用 7 題(12 分鐘)**:

| # | Block | Verbatim 問題 |
|---|---|---|
| Q1 | Phase transition | 「Phase 1 你列了 N 個訊號,讓你決定停下、進 phase 2 的下一個具體動作是什麼?(按 enter? 移動 cursor? 開新 section?)」 |
| Q2 | Phase transition | 「Phase 2 你挑 3 項時,先挑哪一個 timestamp?第一個選擇前的最後一個動作是什麼?」 |
| Q3 | 模態切換 | (若有切換)「切換 timestamp 是 X,切換前你正在做什麼 keystroke 序列?切換後第一個動作是什麼?」 |
| Q4 | Reference behavior | (若有 open reference)「Open reference timestamp 是 X,open 完看了哪一段?後續 30 秒內第一個動作是什麼?」 |
| Q5 | Stuck-episode context | (若日誌有 E003 flag)「Timestamp X 系統判定你 stuck-episode,當下你的內在狀態用『動作』描述:你的手在做什麼?眼在看什麼?」 |
| Q6 | Day-of artifact | 「今天 task 之外有什麼 event 可能影響你的 baseline?(睡眠時數 / 前一晚是否在想 P01)」 |
| Q7 | LCS emergent | 「走查中有什麼 unexpected 出現的事?(框架 mis-detect / phase 切換時機怪 / 任何 protocol 沒預期到的)」 |

**Intervention run 用 10 題(15 分鐘)** = baseline 7 題 + 介入 3 題:

| # | Block | Verbatim 問題 |
|---|---|---|
| Q5'(取代 baseline Q5) | Intervention context | 「介入 #1 出現 timestamp 是 X,當下你正在做什麼具體 keystroke / stroke?」 |
| Q8 | Intervention reaction | 「看到介入 #1 後,你的下一個 keystroke 或 stroke 是什麼?是繼續原方向、修改、還是暫停?」 |
| Q9 | Intervention outcome | 「介入 #1 之後 5 分鐘內,task content 怎麼變化?(用框架提供的 file diff 對照描述)」 |
| (Q5/8/9 介入 #2 / #3 若有) | (重複) | |

**Wording 設計原則**:
- 全問「動作」/「keystroke」/「timestamp」/「具體變化」,不問「感覺」/「想法」/「為什麼」
- 動作是日誌可驗算,感覺是 self-report
- 為什麼會誘導 rationalization(回答時編理由),避免

**Vague answer fallback bank**:

每個 main Q 對應 2 個 pre-written follow-up probe,存 JSON。AI 用 rule-based 偵測 vague(無動詞 / 無 specific timestamp)→ 觸發對應 probe。仍 vague → 標 `[VAGUE_ANSWER]` 進 §3.6 LCS emergent。

### V2-3d:Recording(無 audio)

Chat log 本身就是 transcript,auto-logged 到 `.jsonl`,完全 reproducible。

```
walkthrough_protocol/runs/{run_id}/llm_interviewer_audit.jsonl
```

無需 audio 錄製 + 後續 transcription 步驟。

### V2-3e:Interview → §4 寫作素材對應

| Interview Q | §4 寫作素材對應 |
|---|---|
| Q1-2 phase transition | §4.2 走查軌跡(P01 vs P02 phase 切換時機對比) |
| Q3 模態切換 | §4.3 五個壓力亞型(E006 strategy_diversity 行為 narrate) |
| Q4 reference behavior | §4.3(E005 active_observation 行為 narrate) |
| Q5' intervention context | §4.4 三分支模型 ★(介入 trigger 時的 user state 具體描述) |
| Q8 intervention reaction | §4.4 ★(三分支 a/b/c 的 raw evidence) |
| Q9 intervention outcome | §4.4 ★(分支 a/b 與 c 的具體差異) |
| Q7 LCS emergent | §3.6 補進 emergent column / §5.5 limitations |

### V2-3f:Day 3 Cross-condition synthesis interview

獨立做,跑完 4 條後第三天(5/23):
- 對比 P01 vs P02 行為差異的具體 artifact 對照
- LCS audit 走一遍
- §3 哪邊發現需要修(走查中允許修補的紀錄)

---

## V2-4:日誌格式 + 執行框架建構排程

### V2-4a:Log schema(雙格式 CSV + JSONL)

**Base fields**:
```
timestamp_ms          毫秒級時間戳
event_type            keystroke / file_diff / ref_open / modality_switch
                      / fsm_transition / intervention / interview_qa
state                 當下 FSM 狀態
modality              當下模態(text / sketch / diagram)
duration_ms           在當前 state 已 dwell 多久
```

**7 觀測欄位(§3.7)**:
```
subtle_indicator_visible_ms      UI 提示顯示 timestamp
intervention_hint_shown_at_ms    AI 介入顯示 timestamp(介入路徑 only)
user_response_to_hint            accept / reject / ignore / modify
reference_browse_count           累積打開 reference 次數
reference_browse_diversity       打開的 unique ref 類型數
subsequent_task_outcome          介入後 task outcome
time_to_recovery_ms              從 stress event 回 BASELINE 的時間
```

**Puzzle vars snapshot**(每 event 附該時刻 8 個 puzzle var 值)。

### V2-4b:Per-event row 範例

```json
// FSM transition event
{
  "timestamp_ms": 1716250130123,
  "event_type": "fsm_transition",
  "state_from": "BASELINE",
  "state_to": "STRESS_HESITATION",
  "trigger_event": "E002",
  "trigger_details": {
    "pre_expression_dwell_ms": 3247,
    "threshold_breached": "hesitation_threshold_ms (3000)"
  },
  "puzzle_vars": {...}
}

// Intervention event
{
  "timestamp_ms": 1716250425789,
  "event_type": "intervention",
  "state": "STRESS_FRUSTRATION",
  "modality": "text",
  "intervention_id": "int_1",
  "intervention_hint_shown_at_ms": 1716250425789,
  "llm_input_full": "{system prompt + user prompt full text}",
  "llm_output_full": "也許環境訊號不是 visible 的,而是 ambient 的",
  "llm_audit_ref": "llm_wizard_audit.jsonl#L42",
  "puzzle_vars": {...}
}
```

### V2-4c:Log → RQ2 三標準驗證(自動 script)

| 標準 | Verification 邏輯 |
|---|---|
| **A. LCS 100% 文件化處置** | 讀 all `runs/*/lcs.jsonl`,assert 每 row 的 `resolution_method` 欄位非 null |
| **B. FSM 14 轉移 per-persona 全覆蓋** | 對 P01:union of state_from→state_to from baseline + intervention runs;assert size ≥14。P02 同理 |
| **C. 7 觀測欄位 per-persona 全非空** | 對 P01:每欄位至少一個非 null value(across baseline + intervention)。P02 同理 |

Output:`walkthrough_protocol/runs/rq2_verification_report.md`,列每標準的 pass/fail + 缺哪些 transition / 缺哪些 column。

Fail 的標準直接寫進 §3.6 LCS emergent 或 §5.5 limitations。

### V2-4d:檔案組織(見 V4)

### V2-4e:建構排程(5/19-5/24)

```
5/19 Mon(整天,~7 小時)
  AM(3 hr):
    □ Install Ollama + pull qwen2.5:7b-instruct-q4_K_M
    □ 中文 smoke test:給 5 個 sample STRESS context,看 Wizard prompt 出力流暢度
    □ 若 Qwen 弱,測 Llama 3.1 8B(備案)
    □ Lock reproducibility_lock.yaml
  PM(4 hr):
    □ Build task_interface.py(tkinter simple,~150 LOC)
    □ Build event_capture.py(keystroke timer + file diff,~100 LOC)
    □ Build logger.py(CSV + JSONL writer,~80 LOC)

5/20 Tue(整天,~7 小時)
  AM(3 hr):
    □ Build fsm_observer.py(read events → emit transitions,~200 LOC)
      ★ STRESS state detection 邏輯按 V2-5a 規則實作
    □ Build llm_wizard.py(call Ollama with system+user prompt,~120 LOC)
  PM(4 hr):
    □ Build llm_interviewer.py(chat loop + question_bank dispatch,~150 LOC)
    □ 整合 smoke test:15 分鐘短 run,確認所有日誌欄位有值
    □ Debug + 修補

5/21 Wed = P01 走查日
  09:00-12:00  Run 1 + Run 2(中間 break)
  下午 buffer:處理 harness bug(若有)

5/22 Thu = P02 走查日
  09:00-12:00  Run 3 + Run 4

5/23 Fri = Synthesis
  AM:Cross-condition synthesis interview(30 分鐘)+ RQ2 verification script
  PM:Log → §4 raw quote bank 提取 + §3 修補 review(若 LCS 重大)

5/24 Sat = First draft writing
  §1 + §4 + §6 + abstract draft
```

**風險點 + mitigation**:

| Risk | Mitigation |
|---|---|
| 框架 build 跑超 → 吃 5/21 走查 | 不優化框架(能跑就好,~800 LOC 上限),smoke test 不過再 debug 不重構 |
| 5/20 才發現 STRESS state detection 邏輯沒定 | V2-5 已先鎖定 |
| Qwen 中文 smoke test fail | 5/19 AM 第一件事就測,fail 切 Llama 3.1 8B |
| 5/23 RQ2 verification 發現某標準 fail | 不重跑走查,直接寫進 §5.5 limitations 或 §3.6 LCS emergent |

---

## V2-5:STRESS 狀態偵測精確度

### V2-5a:四個 STRESS 狀態的偵測規則

| 狀態 | 觸發規則 | 所需原始事件 |
|---|---|---|
| `STRESS_HESITATION` | `pre_expression_dwell_ms > hesitation_threshold_ms`(預設 3000) | 鍵盤輸入時間戳 + 任務階段啟動時間戳 |
| `STRESS_FAILURE` | 5 分鐘移動窗格內「淨內容成長 < 10 字」AND「鍵盤敲擊數 > 0」 | 鍵盤輸入事件 + 檔案差異快照 |
| `STRESS_FRUSTRATION` | 5 分鐘窗格內 ≥2 次進入 `STRESS_FAILURE` AND 至少 1 個情緒訊號(見 V2-5b) | 狀態轉移日誌 + 鍵盤敲擊細節序列 |
| `STRESS_REJECTION` | 介入提示顯示後 30 秒內,使用者下一個鍵盤敲擊不修改原方向 | 介入時間戳 + 後續鍵盤敲擊序列 |

**`STRESS_FAILURE` 子模式區分**(都歸 `STRESS_FAILURE`,日誌另開 `failure_subtype` 欄位):
- `revision_heavy`:鍵盤敲擊 > 50 AND 內容成長 < 10
- `stagnation`:鍵盤敲擊 < 5 AND 內容成長 < 5
- `mixed`:其他

**重要變更**:`frustration_repeat_threshold` 從鎖螺絲場景的 `2 次 / 15 秒` 改為 SC02-EC 認知任務的 `2 次 / 5 分鐘`。寫入 `puzzle_vars_default.yaml`,protocol 公開時揭示變動理由「認知任務週期慢,15 秒窗格不適用」。

### V2-5b:情緒訊號的具體門檻(operationalize)

| 訊號 | 操作型定義 | 門檻 |
|---|---|---|
| `rapid_retry` | 同段內容「輸入 X 字 → 刪除 X 字 → 重輸相似 X 字」循環。相似 = Levenshtein distance ≤ 內容長度 30% | 30 秒內 ≥3 次循環 |
| `large_delete` | 單次連續退格 burst 移除佔當下 session 累積內容 ≥80% 的字 | 1 次即觸發 |
| `type_then_cancel` | 輸入 ≥5 字後立即 undo / escape / Ctrl-Z | 60 秒內 ≥2 次 |

### V2-5c:門檻策略 — 同一門檻,差異化詮釋

**選擇:同一門檻(P01 / P02 都用 `hesitation_threshold_ms = 3000`),不分人物誌**

理由:
- 量測一致性(同一把尺)> 量測直覺貼合性
- 5000ms 對 P02 是猜的,沒實證根據;3000ms 對 P01 也是猜,但兩個用同一把尺至少 internally consistent
- 「P02 頻繁觸發 `STRESS_HESITATION`」這個現象本身就是 §4.2 走查軌跡的 finding
- 寫作時用 hedging 語氣(「頻繁觸發 `STRESS_HESITATION` 在 P02 案例中可能反映高模糊容忍的觀察策略,而非壓力反應」),配對 §3.6 LCS emergent column 標註

### V2-5d:與 WESAD stress 的語意對應(只在寫作層)

```
WESAD stress 頂層類別(物理生理訊號定義)
        ↓ semantic 細分(行為訊號定義)
本研究的 4 個 STRESS 亞型(behavioral subtypes):
  STRESS_HESITATION  → WESAD stress 下「啟動阻塞」型(行為層猜測對應)
  STRESS_FAILURE     → WESAD stress 下「執行困難」型
  STRESS_FRUSTRATION → WESAD stress 下「累積爆發」型
  STRESS_REJECTION   → 介入觸發的「拒絕反應」型(transient)
```

**Hedging 用詞鎖定**:
- ❌ 不寫「對齊」(對齊 = 訊號一致)
- ❌ 不寫「等同於」
- ✅ 寫「合理對應(plausibly correspond to)」
- ✅ 寫「在語意層細分(semantically subdivided within WESAD stress umbrella)」
- ✅ 寫「訊號層完整對齊留未來實證工作」

→ §3.5 與 §5.2 改寫用詞時嚴格跟這套詞表對齊。

### V2-5e:偵測準確度 fallback(三層防呆)

1. **介入頻率上限**:60 分鐘最多 3 次 / 兩次介入間最少冷卻 5 分鐘
2. **狀態轉移合理性檢查**:狀態轉移必須有上一個有效事件支撐;異常轉移(例 `BASELINE → STRESS_FRUSTRATION` 直接跳)標 `anomalous_transition` 欄位 → 進 §3.6 LCS emergent
3. **訪談稽核**:Q5 / Q7 user 標註的偵測異常 → 進 LCS emergent

→ **無 user 即時介入修正**(會破壞 E007 觀察),全靠事後稽核 + 寫作層揭露。

---

## V2-6:§3 修補的升級機制

### V2-6a:議題分級(三層)

| 層級 | 性質 | 範例 | 處理 |
|---|---|---|---|
| 第一層(小) | 參數操作型 | puzzle var 預設值不對 | 就地調整 + 記 LCS emergent + 繼續 |
| 第二層(中) | 框架內部不一致,寫作可 hedging | P02 過頻觸發 / 某 FSM 轉移無觸發 | 不停,記 LCS emergent,寫作 reframe |
| 第三層(大) | 結構性方法論斷裂 | E007 三分支都觀察不到 | 立刻停,進評估流程 |

### V2-6b:評估流程(每條 run 結束後 15 分鐘 review)

```
1. 跑 RQ2 三標準快速驗證 script(V2-4c)
2. Quick triage:
   - 全 pass + 無異常 → 繼續
   - 部分 fail / 異常 < 30% → 寫 LCS emergent + 繼續
   - 完全 fail / 異常 ≥ 30% → 觸發第三層
3. 結論寫入 escalation_log.md
```

異常率定義:
- FSM 轉移異常率 = 異常轉移 / 全部轉移
- 觸發異常率 = 三分支觀察 fail(100% 都 ignore 或 100% 都 accept)

### V2-6c:第三層決策流程(1 小時評估)

```
1. 根本原因診斷(20 分鐘):框架 bug? §3 設計漏洞? puzzle var 錯? 走查情境不適合?
2. 修補成本評估(20 分鐘):修框架 1-3 hr / 改 §3 寫作 30 min / 重跑 60 min × N 條
3. 決策(20 分鐘):
```

| 情境 | 決策 | 5/24 影響 |
|---|---|---|
| 框架 bug,< 2 hr 可修 | 修 + 重跑該 run | 低 |
| §3 reframe,走查資料仍可用 | 改 §3 + 繼續下條 | 低 |
| 大漏洞,需重設計重跑全部 | **停下評估是否延後 5/24 / 砍 scope / 改投後續 venue** | 高 |

### V2-6d:修補後的論文文件化責任

三處揭露:
1. **§3.6 LCS emergent column** — 每個議題寫一筆,凍結時間點為 run N 結束時
2. **§5.5 limitations** — 揭露修補本身與 RtD 範式立場
3. **`walkthrough_protocol/runs/escalation_log.md`** — 公開時一起 push

### V2-6e:Escalation log schema

```markdown
## escalation #N
- timestamp: 2026-05-21 HH:MM:SS
- triggered_after_run: run_id
- level: 1 / 2 / 3
- issue_description: |
    具體描述
- root_cause: 原因
- decision: 決定做什麼
- modification_cost: 分鐘
- 5_24_deadline_impact: 無 / 低 / 中 / 高
- documented_in: §3.6 LCS-EM-XX 或 §5.5
```

---

## V3:自我審查 notes

### V3-1:置換項掃描

完整檔內無 TBD / TODO / 待填 等占位符。所有區塊都有具體鎖定值。

唯一「待 5/19 驗證」項:
- V2-2d Reproducibility lock 其他參數(`temperature` / `seed` / `top_p` / `top_k` / `max_tokens`)在 5/19 中文流暢度 smoke test 後鎖定。已標註預期值。

### V3-2:內部一致性

| 檢查 | 結果 |
|---|---|
| V1 架構與後續 V2 各節對應 | ✓ 一致 |
| V2-2c Persona-blind 與 V2-1c 行為簽名比對(同一門檻) | ✓ 一致 |
| V2-5c 同一門檻策略與 V1-2 半自動執行框架 | ✓ 一致 |
| V2-6a 議題分級與 V2-4c RQ2 verification 觸發 | ✓ 一致 |
| V2-3 全 artifact-pointing 問題與 feedback_no_self_report 立場 | ✓ 一致 |
| V2-5d WESAD hedging 用詞與 paper §1 核心命題 | ✓ 一致(已守住「不依賴生理訊號」) |

### V3-3:Scope 檢查

走查 protocol 設計範圍涵蓋:
- 設計層:架構 / 順序 / persona / Wizard / Interviewer / 日誌 / STRESS 偵測 / 升級機制
- 不涵蓋:走查實際執行(那是 5/21-5/22 的事)/ paper §4 / §5 寫作

→ 範圍對應 single implementation plan(主要是 5/19-5/20 執行框架建構)。走查執行與寫作不在 implementation plan 內,但 V2-1b / V2-4e 已給時程框架。

### V3-4:歧義檢查

- `STRESS_FAILURE` 跟 `STRESS_HESITATION` 的區分:已在 V2-5a 用 `pre_expression_dwell` vs 「內容成長 + 鍵盤敲擊」明確區分
- 「介入頻率上限」3 次的解釋:V2-2d 跟 V2-5e 用詞一致(都是 60 分鐘最多 3 次 / 冷卻 5 分鐘)
- 「LCS emergent」與「escalation log」的分工:LCS 是 paper §3.6 章節 entries,escalation log 是 protocol 級紀錄;前者進 paper,後者進 supplementary

### V3-5:未來工作(明示劃界)

明示劃在本論文之外的事項(避免 reviewer 期待誤套):
- 戴心率感測器做生理層校驗(留下一篇 paper)
- N > 2 真實使用者實證研究(留下一篇)
- Wizard / Interviewer 改用其他開源 LLM 比較(留下一篇)
- Cross-scenario 走查擴展(超出 SC02-EC)留下一篇

---

## V4:檔案結構快覽

```
walkthrough_protocol/
├── README.md
├── walkthrough_protocol_design_2026-05-18.md  ← 本檔
├── harness/                                  5/19-5/20 建構
│   ├── task_interface.py                     UI(tkinter)
│   ├── event_capture.py                      鍵盤 + 檔案差異
│   ├── fsm_observer.py                       STRESS 偵測(V2-5a 規則)
│   ├── llm_wizard.py                         Ollama API call
│   ├── llm_interviewer.py                    chat 介面
│   ├── logger.py                             CSV + JSONL 雙寫
│   └── config/
│       ├── reproducibility_lock.yaml         model/temp/seed pin
│       ├── wizard_system_prompt.md           V2-2a 鎖定版
│       ├── interviewer_system_prompt.md      V2-3b 鎖定版
│       ├── question_bank.json                10 main Q + follow-up probes
│       └── puzzle_vars_default.yaml          8 puzzle vars 預設值
├── prompts_versioned/                        prompt 版本快照
│   └── v1.0/
└── runs/                                     5/21-5/22 走查產生
    ├── run_P01_baseline_2026-05-21/
    │   ├── walkthrough_log.csv
    │   ├── walkthrough_log.jsonl
    │   ├── llm_wizard_audit.jsonl
    │   ├── llm_interviewer_audit.jsonl
    │   ├── lcs.jsonl
    │   ├── rq2_verification.md
    │   └── meta.yaml
    ├── run_P01_intervention_2026-05-21/
    ├── run_P02_baseline_2026-05-22/
    ├── run_P02_intervention_2026-05-22/
    ├── escalation_log.md                     V2-6e schema
    └── rq2_verification_aggregate.md         all 4 runs 整合 verification
```

---

## V5:5/19-5/24 整合 timeline

```
5/18 Mon ← 今天
  □ 完成 brainstorming(V1 ~ V2-6 + V3 自我審查 + V4 + V5)
  □ User 審稿本檔
  □ 交棒 writing-plans 產 implementation plan

5/19 Tue
  AM:Install Ollama + Qwen smoke test + lock reproducibility
  PM:Build task_interface.py + event_capture.py + logger.py

5/20 Wed
  AM:Build fsm_observer.py + llm_wizard.py
  PM:Build llm_interviewer.py + 15 min smoke test + debug

5/21 Thu = P01 走查日
  AM:Run 1 P01 baseline + Interview 1
       Run 2 P01 介入 + Interview 2
  PM:buffer(處理可能 escalation)

5/22 Fri = P02 走查日
  AM:Run 3 P02 baseline + Interview 3
       Run 4 P02 介入 + Interview 4
  PM:buffer

5/23 Sat = Synthesis
  AM:Cross-condition synthesis interview + RQ2 verification script
  PM:Log → §4 raw quote bank 提取 + escalation log review

5/24 Sun = First draft writing
  §1 引言 + §4 結果(含 §4.4 三分支主貢獻 ★)+ §6 結論 + abstract draft
```

**關鍵 milestone**:
- 5/18 EOD:本 design doc 鎖定 + push GitHub
- 5/20 EOD:harness smoke test pass
- 5/22 EOD:4 條走查全跑完
- 5/24 EOD:first draft
- 5/31:投稿

---

## ⚠️ 2026-05-19 FSM 方法論調整紀錄(實作期間發現)

走查框架實作期間,以下幾個 FSM 議題比 paper §3.4/§3.5 原版規格更具體化或微調。Paper 寫作時需要相應 update / disclose:

### 1. STRESS_REJECTION 觸發改 explicit user click(取代 implicit keystroke 分析)

- **Paper §3.4 Table 3 原版**:E007a/b/c 觸發條件包含 `response = ignore` / `response = accept`,但沒明示「response」如何偵測 — 預設為隱式 keystroke pattern 分析(user 下一個 keystroke 是否修改原方向 → 判定 accept/ignore)。
- **實作版**:在介入 banner 加 3 個按鈕(`採用` / `修改` / `忽略`),user **明確** 表達反應。理由:
  1. Accept-Modify-Ignore 三者用 keystroke 分析無法可靠區分(尤其 Chinese IME 環境)
  2. 明確 click 對應 §3.4 Table 3 `response` 欄位,reviewer 不會質疑「response 如何 operationalize」
  3. 倫理透明度:user 知道自己在表達反應,不被「演算法默默歸類」
- **Paper 需 update**:§3.4 Table 3 E007a/b/c row 加註 「response detection: explicit user click via intervention banner (採用 / 修改 / 忽略)」
- **如未明確點且 30 秒過期** → 視為 ignore(timeout fallback)

### 2. AMUSEMENT_SUCCESS 直接入口閾值(spec 未定,實作明定)

- **Paper §3.5 原版**:AMUSEMENT_SUCCESS 「進入條件:持續成功 + low cognitive struggle」 — 無精確閾值
- **實作版**:`AMUSEMENT_FLUENT_WINDOWS_THRESHOLD = 3`(連續 3 個 window 都流暢輸入 + 無 STRESS_* 觸發 → BASELINE → AMUSEMENT_SUCCESS)
- **理由**:給「持續」一個 operationalizable 定義。3 是 minimum 「sustained」門檻
- **Paper 需 update**:§3.5 加 puzzle var #9 或文字注記「sustained_success_window_count: 3」

### 3. E007a / E007b 分類時機(spec 未定,實作明定)

- **Paper §3.4 Table 3 原版**:E007a `task_continued=TRUE` / E007b `subsequent_failure=TRUE`,但沒明示觀察多久才判定
- **實作版**:STRESS_REJECTION 進入後,**下個 window review** 即分類:fluent → BASELINE (E007a),stuck → STRESS_FAILURE (E007b)。觀察窗格長度 = `failure_window_review_seconds`(production 5 min / test 15 sec)
- **Paper 需 update**:§3.4 Table 3 E007a/b row 加註 「classification at next window review (≈ 5 min post-rejection)」

### 4. Phase 邊界 FSM reset

- **Paper §3.5 原版**:沒明示 phase 切換對 FSM 的影響
- **實作版**:phase 1 → 2 切換時,若 FSM 非 BASELINE,先 force transition 到 BASELINE(trigger: `phase_boundary_reset`),再進 phase 2
- **理由**:避免 cross-phase anomalous transition(例 phase 1 結束時在 AMUSEMENT_SUCCESS,phase 2 首字若觸發 HESITATION 會是 anomalous);讓兩個 phase 在 FSM 觀察上有 clean boundary
- **Paper 需 update**:§3.5 加注「phase boundary triggers FSM reset to BASELINE」

### 5. 跨 state auto-route via BASELINE

- **架構**:若 attempt_transition (from, to) 不合法但 (from, BASELINE) 與 (BASELINE, to) 都合法,自動 emit 中介 (from → BASELINE) + 主 (BASELINE → to)
- **理由**:14 條 ALLOWED_TRANSITIONS 沒涵蓋所有可能 from-to 組合(例 AMUSEMENT_SUCCESS → STRESS_FAILURE 必須經 BASELINE 中介)。Auto-route 確保不會誤標 anomalous + 保持 14 條 canonical 純淨
- **Log 格式**:中介 transition 標 `trigger_details.auto_routed = true`,易識別

### 6. 自我循環(self-loop)抑制

- **規則**:`attempt_transition` 中若 from_state == to_state,不發 event(side effects 仍跑)
- **理由**:同 state 重觸發(例 STRESS_FAILURE 連續 stuck 多個 window)若每次都 emit,14 條 transitions 計數會膨脹 + 被誤標 anomalous(self-loop 本就不在 14 條內)

### 7. STRESS_HESITATION / STRESS_FAILURE 自動 recovery 至 BASELINE

- **Paper §3.5 原版**:ALLOWED_TRANSITIONS 包含 (STRESS_HESITATION, BASELINE) 與 (STRESS_FAILURE, BASELINE),但沒實作觸發
- **實作版**:在 `on_window_review` 加 recovery 條件 — 若當前在 STRESS_HESITATION / STRESS_FAILURE,且此 window 觀察到流暢輸入(`keystroke_count > 0 AND net_growth >= 10`),自動 transition 回 BASELINE
- **Paper 需 update**:§3.5 transition 描述加「recovery via fluent input observation」

---

## ⚠️ 2026-05-18 03:48 UI 層 pivot 紀錄

第一次 tkinter UI smoke test 凌晨 03:33 發現視覺品質不足 + readline re-entry bug 後,決定 pivot 到 web UI(FastAPI + HTML)。

- 新 design doc:[`web_ui_pivot_design_2026-05-18.md`](web_ui_pivot_design_2026-05-18.md)
- Aesthetic 方向:editorial / academic journal
- 既有後端 modules 不動,只重寫 UI 層
- `harness/task_interface.py` 保留但 deprecated

---

## 連結

- Session handoff:`../v4/session_handoff_2026-05-18.md`
- IEEE attribute reference:`../v4/IEEE_attribute_reference.md`
- IEEE paper draft:`../v4/IEEE_paper_draft_2026-05-06.md`
- Persona attribute definitions:`../v4/persona_attribute_definitions_2026-05-04.md`
- Gap analysis:`../v4/gap_analysis_2026-05-10.md`
- Web UI pivot:`web_ui_pivot_design_2026-05-18.md`
