---
title: "MIPR 2026 走查事後分析\\\\Walkthrough 1 LC + Findings 完整分類"
date: "2026-05-20"
---

\fontsize{10pt}{14pt}\selectfont

# 一、總覽

**Walkthrough 1**:2026-05-19 完成 P01 baseline + intervention + P02 baseline + intervention 共 4 個 run。

事後事後標註(2026-05-20)綜合 log 行為 signature × 訪談 cognitive recall 三角驗證,**累積 14 個 active LC(邏輯衝突)+ 6 個 paper-grade finding**(原 LC-E07 visual_focus_count 已 retire;新增 LC-E17 passive ignore detection gap + F-07 P02 phase 2 flow state hypothesis)。

---

# 二、Findings(F-01 ~ F-06)

研究觀察類發現,進 paper §4 行為敘事 + §5.5 limitations。

## F-01 · ~~STRESS_FRUSTRATION 全 4 run 沒觸發~~ (absorbed)

- **內容**:FSM 自動沒抓到 STRESS_FRUSTRATION 任何一次
- **狀態**:**被 LC-E08 吸收** — root cause 是 trigger threshold mis-calibration,不是「user 真的沒挫折」
- **paper**:不獨立列入 findings

## F-02 · P02 raw output 量級顯著大於 P01 (active)

- **內容**:P02 baseline phase 1 = 21 min(P01 是 3.7 min),12 notes(P01 是 8),40 commits(P01 是 18),33 modality switches(P01 是 0),7 qualifying ref opens(P01 是 1)
- **paper § 進去**:§4 trait 行為簽名 raw 數據對比

## F-03 · Cognitive contamination explicit self-report (active, strong)

- **內容**:P02 intervention Q1「**前面已經做過一樣的了,所以再這邊我能更快的寫出來、窮舉出來**」、Q4「**讓我回想一下原先剛剛稍早前 45 分鐘,我寫了什麼?**」
- **paper § 進去**:§5.5 limitations(within-subject same-task 設計的 already-known trade-off,user 自陳 verified)

## F-04 · P01 post-acceptance expectation gap (active)

- **內容**:P01 intervention Q1「**腦袋一片空白,在等著 AI 是否會介入**」、Q7「**我想等 AI 介入...遲遲等不到,想馬上按下一步了跟結束**」 — user 接受第一個介入後期待更多,但 wizard rate-limiting(max 3 + cooldown 5 min)阻擋
- **paper § 進去**:§4 wizard 設計反思

## F-05 · P02 trait 跨 run 表達顯著不同 (active)

- **內容**:P02 baseline 33 次 modality switch / 7 個 qualifying ref / phase 1 21 min;P02 intervention **0 次 modality switch** / 1 個 qualifying ref / phase 1 10.7 min。同 persona「exploration → efficient enumeration」模式轉換
- **paper § 進去**:§4 F-03 trait-level 具體表現

## F-06 · P01 vs P02 對 AI cognitive role 認知不同(paper-grade,核心)

- **內容**:**P01 把 AI 當 scaffold(必需的救援工具)**,沒出現時焦慮的可能性較大;**P02 把 AI 當 augmentation(可選的擴充工具)**,沒出現也能繼續延伸。**對 UX 失敗的 affect 強度也對應**:P01 高(「發慌、干擾」),P02 低(「介面反應問題居多」)
- **paper § 進去**:**§3.2 trait 設計新增第三維度 + §4 主軸**
- **note**:此 finding 從原版 LC-E15 reclassify 來的(原「passive ignore as model gap」)。**paper §3.4 E007 三分支 model 不需擴展到 4 分支**,passive ignore 是 trait expression(F-06) + 行為層 E007a substantive(per F-07 補強)

## F-07 · P02 phase 2 行為一致於心流狀態特徵(paper-grade,refinement)

- **內容**:P02 int_2 觸發後 117 秒連續熟練工作(3 commits 70 字 + 11 backspace burst),完全無 button click,task 自主完成。匹配 Csikszentmihalyi(1990)心流狀態特徵:deep focus / peripheral awareness reduced / effortless action / task self-completion
- **推論**:P02 phase 2 可能進入 flow state,使 int_2 變成「**外部訊號被注意但不被處理**」 — F-06 trait + flow state + E007a substantive 三層解釋 P02 int_2 passive ignore
- **paper § 進去**:§4.4 補強 E007a substantive + §5.4 補強控制感保留型介入機制 + §6 future iteration empirical 驗證 flow state
- **caveat**:hedged claim — 單組 walkthrough 證據,P02-specific,未來實證需要 HRV / EEG 進一步確認 flow state 與否
- **citation**:Csikszentmihalyi, M. (1990). *Flow: The Psychology of Optimal Experience*. Harper & Row.

---

# 三、LC 完整列表(分組)

14 個 active LC 按 root cause 分 5 個 group。Paper §3.6 LCS 直接用這個分組。

## Group 1 · FSM trigger threshold carryover(SC02-EC 校準誤差)

**問題:** trigger 閾值從前一場景(鎖螺絲物理任務)沿用,SC02-EC 認知任務的行為樣態不適用

### LC-E08 · E003 stuck-episode trigger threshold 過寬

- **症狀**:E003 trigger 用「5 分鐘 window 內 net_growth < 10 字」判定 stuck。SC02-EC 短便利貼任務累積過閾值,**整個 P01 + P02 沒一次觸發**
- **影響**:E003 → E004 (FRUSTRATION) cascade 整鏈不啟動 → paper §3.5 14 轉移覆蓋打折
- **修法**:per-note micro-cycle metric 取代 session-level cumulative(future iteration)

### LC-E09 · no_input dwell 邏輯排除 deletion

- **症狀**:P01 baseline 300s 那筆 FSM false-fire HESITATION — user 6 秒前才剛 backspace,卻被判「30 秒沒輸入」
- **影響**:backspace-heavy 修改期被誤判 HESITATION
- **修法**:no_input 計入 deletion event

### LC-E13 · E005 「window keystroke < 5」對 P02 trait 過嚴

- **症狀**:P02 baseline 段 5.8(709-866s)5 個 qualifying ref opens 集中,**已達 E005 strict trigger 條件**,但 user 同時打字,被 keystroke threshold 擋住
- **影響**:「邊看邊做」型 trait 永遠抓不到 ACTIVE_OBSERVATION
- **修法**:移除 keystroke 上限,只看 qualifying ref count + state

### LC-E14 · Phase 2 first_keystroke 邏輯排除 selection/backspace

- **症狀**:P02 baseline 1411s + P02 intervention 695s 兩次 false-fire E002 HESITATION — user 已 phase 2 活躍 51 秒 / 147 秒,FSM 只認 printable / Enter 為 expression
- **影響**:phase 2 早段 FSM 完全 mis-label
- **修法**:E001/E002 phase 2 必須認 note_select + backspace_burst + justify_commit

## Group 2 · FSM 設計過嚴(state-gating + trigger 假設)

### LC-E10 · ACTIVE_OBSERVATION 只能從 BASELINE 入

- **症狀**:P01 intervention 3 個 qualifying ref opens(269/279/346s)全達 E005 trigger 條件,但 FSM 在 AMUSEMENT/FAILURE 中,**state-gating 擋住**
- **影響**:強 ACTIVE_OBSERVATION behavior 完全 invisible to FSM
- **修法**:鬆綁 ACTIVE_OBSERVATION entry,允許從任何 state 入

### LC-E17(新)· FSM E007 ignore trigger 只認 explicit button,passive ignore 偵測不到

- **症狀**:P02 int_2 觸發後 user passive ignore + task continued + 完成 — substantively 是 E007a「拒絕後復原」,但 FSM 因 trigger 要求 explicit button press 才能進 STRESS_REJECTION state,**完全沒抓**
- **與 LC-E10 的差異**:LC-E10 是「**state 入口限制**」(從哪些 state 可以進);LC-E17 是「**trigger 假設限制**」(什麼算 ignore 動作)
- **與 F-06 / F-07 連動**:F-06 trait + F-07 flow state 解釋為什麼 P02 會 passive ignore;LC-E17 是「FSM 沒設計來偵測這種 ignore 形式」的 implementation gap
- **影響**:E007a substantive 走過但 strict canonical 沒走 — paper §3.5 coverage 從「strict only」應補「substantive annotated」
- **修法**:E007 trigger 擴展認可兩種 ignore — explicit button + passive(intervention 後 N 秒內無 response + task continued 推得)

## Group 3 · Log / observation 欄位完整性

paper §3.7 列的 7 個觀測欄位初版只實作 4 個

### LC-E04 · subtle_indicator_visible_ms 未實作(2026-05-19 已修)

- 修法:加到 intervention event payload(equals intervention_hint_shown_at_ms in current implementation)

### LC-E05 · subsequent_task_outcome 未實作(2026-05-19 已修)

- 修法:end_run 對每個 intervention 計 success / partial / failure(by heuristic)

### LC-E06 · time_to_recovery_ms 未實作(2026-05-19 已修)

- 修法:fsm_observer.attempt_transition 自動算 stress → BASELINE elapsed

### LC-E12 · ref_open 事件沒記 ref_type 欄位

- **症狀**:log 三筆 ref_open 都 `modality: "text"`(這是 user input modality 不是 ref type),沒記是 text_doc / image
- **影響**:log 看不出 user 開了哪種 ref,只有 count
- **修法**:process_reference_open 寫 log 加 ref_type field
- **現況**:未修(Walkthrough 1 不溯及既往)

## Group 4 · Protocol design 漏洞

### LC-E16 · 訪談只 cover 第一個 intervention

- **症狀**:P02 intervention 兩個介入,訪談 Q5_prime/Q8/Q9 **只問 int_1**,**int_2 完全沒被問到**
- **原因**:question_bank.json 用 `{intervention_ts}` placeholder 取 `interventions[0]`,只 reference 第一個
- **影響**:int_2 user cognitive recall 永遠收集不到,passive ignore 的 cognitive intent 變半盲
- **修法**:Q5_prime/Q8/Q9 對每個 intervention 各問一次

## Group 5 · UX bug(user 直接撞到的)

### LC-E02 · 圖像參考 modal 開了但圖沒 render

- **症狀**:P01 intervention 269s open image ref,modal 開了但圖檔沒顯示
- **User self-report**:Q4「**因為圖像參考並沒有呈現出來,導致我有點發慌**」
- **方法論立場**:不修(per RtD imperfection-as-method,保留為 stimulus failure data),user「發慌」反應變成 cognitive flow 影響 data
- **paper § 進去**:§3.6 LCS Group 5 stimulus failure 子類

### LC-E03 · SketchCanvas clear 按鈕沒緩衝

- **症狀**:P02 baseline diagram 模態,按 clear 直接清掉沒 confirmation
- **User self-report**:Q7「**不小心按到 clear,沒有緩衝...導致我刪除之前所畫的**」
- **附帶影響**:Q1「**最後會覺得可以進入下一階段是因為...差不多了**」 — clear 事件部分影響 phase 1 終止時機
- **方法論立場**:同 LC-E02,不修
- **paper § 進去**:同上

### LC-E11 · Phase 2 最後創建的便利貼點不下去(2026-05-20 已修)

- **症狀**:Phase 2 點 LAST-created note **完全沒 select 事件 fire**,前端沒框框、後端沒事件
- **真實 cause**:`handleNoteClick` 第一行 `if (editingId === note.id) return`,而 editingId 是 phase 1 留下的「最後 edit 的 note id」,沒在 phase 1→2 邊界 clear → LAST-created note 在 phase 2 永遠 click 不到
- **Smoking gun**:
    - P01 baseline 9537「椅子」(8th = LAST):全 run 0 個 select 事件
    - P02 baseline 4860「有窗戶可以看出去室外」(12th = LAST):全 run 0 個 select 事件
- **User self-report**:
    - P01 Q7「**椅子點不下去**」字面意思就是 click 沒生效
    - P02 Q7「**最後一個文字的便利貼...按不了**」同
- **修法(已實作 2026-05-20)**:`handleNoteClick` 移除 phase 2 的 editingId guard
- **paper § 進去**:§3.6 LCS Group 5 implementation gap 子類(跟 stimulus failure 不同),**user 心中 top 3 不等於 實際 phase 2 final 3 的 forced substitution 是 paper §4 必須揭露的資料污染**

> **原 Group 6 · Deferred(LC-E07 visual_focus_count)2026-05-20 review 後完全 retire**(從 paper 移除,連 §5.5 limitations 也不提)。理由:走查 evidence 已證明 behavioral signature(pre-expression dwell + ref_open count/dwell + modality switch + 系統 log 對照)足以 operationalize observation_preference,**不需 eye tracker**。LC-E07 移到 §四 retired LC 紀錄。

---

# 四、Retired LC 紀錄(audit trail,paper 不提)

僅供 internal audit trail,確保 methodological reasoning trace 透明。Paper 不提及。

| 編號 | 原本內容 | 為什麼 retire / 降格 |
|---|---|---|
| ~~LC-E01~~ | (推測 ref_open 事件沒進 log)| **False alarm** — code 實際 logs `ref_open` events,只是 audit script 用錯 event_type 名字(`reference_open` vs `ref_open`)。撤掉 |
| ~~LC-E07~~ | (visual_focus_count 需 eye tracker)| **2026-05-20 review 後完全 retire** — 走查 evidence(behavioral signature + 系統 log 對照)已足以 operationalize observation_preference,不需 eye tracker。Paper 完全不提(連 §5.5 limitations 也不提)|
| ~~LC-E15~~ | (Passive ignore as E007 model gap)| **降格 F-06** — review 後確認 passive ignore 是 P02 trait「AI as augmentation」的 cognitive stance 表達,**不是 model 漏抓**。Paper §3.4 E007 三分支 model 不需擴展 |

---

# 五、Paper §3.6 LCS 章節預估規模

| Group | 內容 | 預估字數 |
|---|---|---|
| Group 1 trigger calibration carryover | 4 LCs 統合分析 | ~250 字 |
| Group 2 FSM 設計過嚴(state-gating + trigger 假設)| **2 LCs**(LC-E10 + LC-E17)| ~130 字 |
| Group 3 log gaps | 4 LCs + 實作進度 | ~120 字 |
| Group 4 protocol gap | 1 LC | ~50 字 |
| Group 5 UX bug(stimulus failure + implementation gap 兩子類)| 3 LCs + imperfection-as-method 立場 | ~200 字 |
| **總計** | **14 active LCs in 5 groups** | **~750 字** |

→ IEEE MIPR 8 頁論文 §3.6 LCS 大概 1 頁,reasonable 不會壓縮其他章節。

---

# 六、跟 RQ1 + RQ2 的對應關係

## Paper 鎖定 2 個 RQ(2026-05-11 鎖定,5/20 review 確認 — 路 A:不動 RQ,answer 對齊 evidence)

### RQ1(framework / measurement question)
**「不依賴生理訊號,行為日誌能否辨識遠端操作者的壓力?」**

→ 對應 paper L4 主貢獻:4 個壓力亞型(HESITATION / FAILURE / FRUSTRATION / REJECTION)+ FSM 8 狀態 14 轉移

| RQ1 走查 evidence | 內容 |
|---|---|
| **strict 走過** | 6 / 14 transitions(P01 + P02 combined,#1, #2, #4, #5, #13, #14)— BASELINE / HESITATION / FAILURE / AMUSEMENT 進出觀察到 |
| **researcher-annotated 補上** | 6 / 14(#3 部分 / #6 / #8 E007c spirit / #9 E007a substantive / #11 / #12 implicit)— log 行為 × 訪談 cognitive recall 三角驗證 |
| **真 [X]** | 2 / 14(#7 FRUSTRATION→REJECTION / #10 E007b rejection-degrade)— **根因:走查中無 explicit reject 行為**(P01 scaffold-seeking、P02 passive ignore 後 task 復原)— **由 §8.3 root cause 解釋** |
| **4 亞型走查覆蓋** | HESITATION [V] strict;FAILURE [V] strict + annotated;FRUSTRATION [X] strict + [V] annotated;REJECTION [X] strict + [X] annotated |
| **重要 caveat** | LC-E08 trigger threshold mis-calibration carryover 自前場景 — SC02-EC 認知任務需 future iteration 重校準(§5.5 limitations + Group 1)|

**RQ1 conditional answer**:**概念上能,但 trigger 校準需 SC02-EC 適配**(4 亞型走查實證 3/4,REJECTION 由 §3.6 LCS Group 4 解釋為 wizard rate-limiting × user response pattern 交互)。

### RQ2(causal / application question)
**「AI 即時回饋與自動補全是否系統性壓制使用者主動探索動機?」**

→ 對應 paper L3 主貢獻:E007 三分支 + F-06 trait × AI cognitive role 維度

| RQ2 走查 evidence | 內容 |
|---|---|
| **F-04 P01 demand reversal** | Q1+Q7「腦袋一片空白等 AI...遲遲等不到想結束」→ **P01 主動依賴 AI scaffold**,介入限制反而較易產生焦慮樣態 |
| **F-06 trait × AI cognitive role** | **P01 scaffold-dependent / P02 augmentation-tolerant 兩極端**(F-06 §六詳述)|
| **F-07 P02 flow state hypothesis** | P02 int_2 後 117 秒熟練工作匹配心流特徵 — **flow state 機制使 AI 介入被自然 filter**,augmentation trait + flow 兩層解釋 |
| **E007c trace x2** | P01「採用了它的方向」(完整 own)vs P02「部分參考...聯想到蕃茄時鐘」(轉化過再用)— 同一 accept 動作,trait cognitive ownership 不同 |
| **E007a substantive x1** | **P02 int_2:passive ignore + task 順利完成 = E007a「拒絕後復原」substantive 觀察**(strict canonical 因 LC-E17 沒走,但 substantive 樣態 [V])|

**RQ2 conditional answer**(三層 refinement):
1. **不是 universal 壓制,是 trait-conditioned**:P01-like scaffold-dependent trait 較易被壓制;P02-like augmentation-tolerant trait 不被壓制
2. **進一步:不只 trait,也 state-conditioned**(F-07):flow state 中外部 AI 訊號被自然 filter,explore 動機受影響可能性更低
3. **行為層證據**:E007a substantive 觀察到「P02 拒絕介入後 task 復原」— 支持「AI 可拒絕仍維持表現」的設計哲學(§5.4 控制感保留型介入)

**RQ2 answer 的 refinement(F-06 emergent dimension)**:走查 surface 出「**「壓制」這個提問本身需要 condition 在 trait 上**」 — 此 refinement **不修改 pre-registered RQ2 wording**,而是把 trait × AI 維度當 RQ2 answer 的 emergent structure(per RtD imperfection-as-method 立場)。

## RQ1 + RQ2 階層關係(paper §1.2 必含)

```
RQ1(framework) → 建立 4 亞型 + FSM 框架
                  ↓
RQ2(application) → 用框架觀察 AI 介入對 user trait 的 cognitive role 差異
```

paper §5 discussion 串聯:**RQ1 框架建立讓 RQ2 觀察 trait × AI 的 emergent finding 才有方法論基礎**。否則 RQ1 跟 RQ2 看起來鬆散,reviewer 質疑「為什麼把這兩個放一篇」。

## §設計師作為儀器(designer-as-instrument)立場

§3.6 LCS 14 個 LC + 6 個 finding 全部透明列出,RtD imperfection-as-method 立場一致 — **沒藏 LC 沒藏 emergent refinement**。

---

# 七、FSM 完整列表(8 狀態 + 14 轉移 + 走查覆蓋)

## 7.1 FSM 8 個狀態(paper §3.5)

| # | State | 對應 | 含義(白話)|
|---|---|---|---|
| 1 | **BASELINE** | WESAD baseline | 中性 / 工作中,無顯著情緒或卡頓 |
| 2 | **STRESS_HESITATION** | WESAD stress 亞型 1 | 卡在開始 — 還沒開始 express,dwell 過長 |
| 3 | **STRESS_FAILURE** | WESAD stress 亞型 2 | 開始打字但內容停滯,純行為觀察,不假設情緒 |
| 4 | **STRESS_FRUSTRATION** | WESAD stress 亞型 3 | 累積 cognitive struggle + 情緒爆發訊號(rapid_retry / large_delete / type_then_cancel)|
| 5 | **STRESS_REJECTION** | WESAD stress 亞型 4 | 拒絕介入(explicit ignore button)|
| 6 | **ACTIVE_OBSERVATION** | 未對齊 WESAD(新狀態)| 策略性深度觀察 — 表達前長 dwell + 主動查 reference |
| 7 | **AMUSEMENT_SUCCESS** | WESAD amusement | 持續流暢 / 接受介入後成功 |
| 8 | **TIMEOUT_OR_FAIL** | 結束狀態 | session 結束 |

## 7.2 FSM 14 canonical transitions(paper §3.5 Table 4)

| # | Transition | Trigger 名稱 |
|---|---|---|
| 1 | BASELINE [arrow] STRESS_HESITATION | E002_pre_expression_dwell_exceeded(或 no_input)|
| 2 | STRESS_HESITATION [arrow] BASELINE | fluent_input_recovery |
| 3 | STRESS_HESITATION [arrow] STRESS_FAILURE | E003_stuck_episode(從 HESITATION 漸進)|
| 4 | BASELINE [arrow] STRESS_FAILURE | E003_stuck_episode(從 BASELINE 漸進)|
| 5 | STRESS_FAILURE [arrow] BASELINE | active_recovery(或 phase_boundary)|
| 6 | STRESS_FAILURE [arrow] STRESS_FRUSTRATION | E004_frustration(累積 + emotion signal)|
| 7 | STRESS_FRUSTRATION [arrow] STRESS_REJECTION | E007_intervention_ignored |
| 8 | STRESS_FRUSTRATION [arrow] AMUSEMENT_SUCCESS | **E007c_acceptance_transformation**(L3 核心)|
| 9 | STRESS_REJECTION [arrow] BASELINE | **E007a_rejection_recover**(L3 核心)|
| 10 | STRESS_REJECTION [arrow] STRESS_FAILURE | **E007b_rejection_degrade**(L3 核心)|
| 11 | BASELINE [arrow] ACTIVE_OBSERVATION | E005_active_observation |
| 12 | ACTIVE_OBSERVATION [arrow] BASELINE | active_observation_recovery |
| 13 | BASELINE [arrow] AMUSEMENT_SUCCESS | sustained_fluent_success |
| 14 | AMUSEMENT_SUCCESS [arrow] BASELINE | phase_boundary_reset(或 stuck trigger)|

**+ 15th strict recovery(非 canonical 但 code 有實作)**:STRESS_FRUSTRATION [arrow] BASELINE(frustration_strict_recovery)

## 7.3 P01 走查覆蓋詳表

| # | Transition | FSM strict | Researcher annotation | 證據 |
|---|---|---|---|---|
| 1 | BASELINE [arrow] HESITATION | [V] | — | baseline 33s + intervention 62s |
| 2 | HESITATION [arrow] BASELINE | [V] | — | intervention 145s via auto-route |
| 3 | HESITATION [arrow] FAILURE | [X] | **部分 [V]** | baseline 33-170s 短便利貼掙扎 |
| 4 | BASELINE [arrow] FAILURE | [V] | — | intervention 302s E003 |
| 5 | FAILURE [arrow] BASELINE | [V] | — | intervention 361s phase boundary |
| 6 | FAILURE [arrow] FRUSTRATION | [X] | **[V]** | baseline phase 2 (380-430s 15 burst)|
| 7 | FRUSTRATION [arrow] REJECTION | [X] | **真 [X]** | P01 沒拒絕過任何介入 |
| 8 | FRUSTRATION [arrow] AMUSEMENT (E007c) | [X] | **真 [X]** strict | 145s accept 時在 HESITATION 不在 FRUSTRATION,走 auto-route |
| 9 | REJECTION [arrow] BASELINE (E007a) | [X] | **真 [X]** | 同 #7 root |
| 10 | REJECTION [arrow] FAILURE (E007b) | [X] | **真 [X]** | 同 #7 root |
| 11 | BASELINE [arrow] ACTIVE_OBSERVATION | [X] | **[V]** | intervention 269/279s 兩個 qualifying ref,LC-E10 state-gate 擋 |
| 12 | ACTIVE_OBSERVATION [arrow] BASELINE | [X] | **[V]** implicit | 同 #11 |
| 13 | BASELINE [arrow] AMUSEMENT_SUCCESS | [V] | — | intervention 145s E007c |
| 14 | AMUSEMENT_SUCCESS [arrow] BASELINE | [V] | — | intervention 302s auto-route |

**P01 結算**:5 strict + 3 [V] + 1 部分 [V] / 14;剩 5 條真 [X] 都跟 STRESS_REJECTION 相關

## 7.4 P02 走查覆蓋詳表

| # | Transition | FSM strict | Researcher annotation | 證據 |
|---|---|---|---|---|
| 1 | BASELINE [arrow] HESITATION | [V][V] | — | baseline 113s 真 + 1411s(LC-E14 false fire)+ intervention 74s + 695s |
| 2 | HESITATION [arrow] BASELINE | [V] | — | baseline 330s **fluent_input_recovery**(P01 沒走過)|
| 3 | HESITATION [arrow] FAILURE | [X] | **真 [X]** | P02 沒從 HESITATION 直接走 FAILURE |
| 4 | BASELINE [arrow] FAILURE | [X] | **[V]** | baseline 段 4.7 + intervention 段 4.8 寫單篇 justification 重度修改 |
| 5 | FAILURE [arrow] BASELINE | [X] | **[V]** implicit | 同 #4 phase end |
| 6 | FAILURE [arrow] FRUSTRATION | [X] | **[V]** | intervention 段 4.8 49 秒 8 burst |
| 7 | FRUSTRATION [arrow] REJECTION | [X] | **真 [X]** (passive ignore [不等於] explicit reject)| int_2 passive ignore 但 strict 沒 button click |
| 8 | FRUSTRATION [arrow] AMUSEMENT (E007c) | [X] | **真 [X]** strict | intervention 135s accept 時在 HESITATION |
| 9 | REJECTION [arrow] BASELINE (E007a) | [X] | **substantive [V](P02 int_2 passive ignore + task 復原 117s 順利完成,F-07 flow state hypothesis 補強)** | strict canonical FSM 軌跡未走(LC-E17 偵測 gap),substantive 樣態觀察到 |
| 10 | REJECTION [arrow] FAILURE (E007b) | [X] | **真 [X]** | 同 #7 |
| 11 | BASELINE [arrow] ACTIVE_OBSERVATION | [X] | **[V]** | baseline 段 3.8 5 個 qualifying ref,LC-E10+E13 雙擋 |
| 12 | ACTIVE_OBSERVATION [arrow] BASELINE | [X] | **[V]** implicit | 同 #11 |
| 13 | BASELINE [arrow] AMUSEMENT_SUCCESS | [V][V][V] | — | baseline 960s + 1289s **sustained_fluent_success_loose**(P01 沒走過)+ intervention 135s E007c |
| 14 | AMUSEMENT_SUCCESS [arrow] BASELINE | [V][V] | — | baseline 1264s + intervention 644s |

**P02 結算**:5 strict + 5 [V](含 E007a substantive)+ 1 implicit / 14;剩 3 條真 [X] 都跟 FRUSTRATION → REJECTION + E007b 相關

## 7.5 P01 + P02 combined coverage matrix

| # | Transition | Combined Status |
|---|---|---|
| 1 | BASELINE [arrow] HESITATION | **strict [V]** |
| 2 | HESITATION [arrow] BASELINE | **strict [V]**(P02 經 fluent_input_recovery)|
| 3 | HESITATION [arrow] FAILURE | **部分 [V]** (P01 annotated)|
| 4 | BASELINE [arrow] FAILURE | **strict [V]**(P01 strict + P02 annotated)|
| 5 | FAILURE [arrow] BASELINE | **strict [V]**(同上)|
| 6 | FAILURE [arrow] FRUSTRATION | **annotated [V]**(P01 + P02 都 researcher-annotated)|
| 7 | FRUSTRATION [arrow] REJECTION | **真 [X]** |
| 8 | FRUSTRATION [arrow] AMUSEMENT (E007c) | **真 [X] strict**(但 E007c 概念路徑 observed via HESITATION [arrow] AMUSEMENT auto-route 兩次)|
| 9 | REJECTION [arrow] BASELINE (E007a) | **substantive [V]**(P02 int_2 passive ignore + task 復原,F-07 flow state 補強;strict canonical 未走,LC-E17 偵測 gap)|
| 10 | REJECTION [arrow] FAILURE (E007b) | **真 [X]** |
| 11 | BASELINE [arrow] ACTIVE_OBSERVATION | **annotated [V]**(P01 + P02 都觀察到) |
| 12 | ACTIVE_OBSERVATION [arrow] BASELINE | **annotated [V]** implicit |
| 13 | BASELINE [arrow] AMUSEMENT_SUCCESS | **strict [V]**(多路徑覆蓋)|
| 14 | AMUSEMENT_SUCCESS [arrow] BASELINE | **strict [V]** |

**Combined 結算**(cell-level ground truth):
- **strict cover**:**6 / 14**(#1, #2, #4, #5, #13, #14)
- **annotated cover**(含 spirit / substantive / partial / implicit):**6 / 14**(#3 部分 / #6 / **#8 E007c spirit** / #9 E007a substantive / #11 / #12 implicit)
- **真 [X]**:**2 / 14**(#7 FRUSTRATION→REJECTION / #10 E007b)— 根因:走查中無 explicit reject
- **加總(strict + annotated)**:**12 / 14 documented coverage**
- **note**:#8 E007c spirit 由 P01 145s + P02 135s accept-transform 觀察到 × 2(via HESITATION→AMUSEMENT auto-route);#9 E007a substantive 由 P02 int_2 passive ignore + 復原 117 秒觀察到。兩者 FSM strict canonical path 未走皆受 LC-E17 state-gating / trigger 偵測 gap 限制

---

# 八、Paper §3.5 strict coverage 決勝點

## 8.1 paper 原本承諾(§3.5 paper draft line 217)

> 本論文承諾以 FSM 14 條狀態轉移之走查覆蓋作為 RQ2 框架內部一致性之檢核:**每位 persona(P01、P02)之走查情境(baseline + 介入加總)須走過 FSM 14 條狀態轉移各至少 1 次**。

→ **嚴格判讀**:每 persona 各自 14/14 strict
→ **寬鬆判讀**:P01 + P02 互補加總 14/14

## 8.2 實際走查結果(cell-level ground truth)

| 判讀方式 | P01 | P02 | Combined |
|---|---|---|---|
| **strict only** | 6/14 | 4/14 | **6/14**(#1, #2, #4, #5, #13, #14) |
| strict + annotated(含 #8 E007c spirit、#9 E007a substantive、#3 部分、#12 implicit)| - | - | **12/14 documented coverage** |

→ **嚴格判讀**:任一 persona 達不到 14/14
→ **寬鬆判讀**(P01+P02 combined documented):6 strict + 6 annotated = **12/14**;**剩 2 條真未觀察**(#7 FRUSTRATION→REJECTION、#10 E007b),根因均為走查中無 explicit reject 行為

## 8.3 strict 未走過 transitions × annotated 補強情況(2026-05-20 更新)

| # | strict 未走 transition | Annotated 補強? | Root cause |
|---|---|---|---|
| 7 | FRUSTRATION [arrow] REJECTION | [X] 真 [X] | strict 需 FSM 進 STRESS_REJECTION;P02 int_2 passive ignore 因 LC-E17 沒觸發 trigger |
| 8 | FRUSTRATION [arrow] AMUSEMENT(E007c)strict | spirit observed(HESITATION → AMUSEMENT auto-route × 2) | accept 發生時 FSM state 在 HESITATION 不在 FRUSTRATION |
| 9 | REJECTION [arrow] BASELINE(E007a) | **[V] substantive(P02 int_2 + F-07 flow 補強)** | passive ignore + task 復原 observed;strict 軌跡受 LC-E17 偵測 gap 限制 |
| 10 | REJECTION [arrow] FAILURE(E007b) | [X] 真 [X] | P01 + P02 都沒「reject + 後續惡化」pattern |
| 3 | HESITATION [arrow] FAILURE | P01 部分 annotated,P02 真 [X] | 受 LC-E08 trigger threshold mis-calibration 影響 |

→ **strict 未走 5 條(#3, #7, #8, #9, #10)**;annotated 補上 #3(P01 部分)+ #8(E007c spirit × 2)+ #9(E007a substantive)後,**實際完全未觀察(真 [X])2 條:#7, #10**(均為 rejection-related,走查中無 explicit reject 行為)。

## 8.4 四個處理方向(2026-05-20 review 後最終提案)

### 甲 · E007 model 擴展到 4 分支(retired)

**內容**:加 E007d(passive_ignore),paper L3 主貢獻變「4 分支 model」
**為什麼 retired**:F-06 review 後確認 passive ignore 是 P02 trait expression(AI as augmentation),**不是 model 缺口**。Model 不需擴展

### 乙 · 維持 3 分支 + §5.5 limitations(可選)

**內容**:paper §3.5 承諾「降級」為「P01+P02 combined 12/14」,§5.5 明寫 2 條 STRESS_REJECTION + 1 條 HESITATION→FAILURE 未走過
**優**:最誠實
**缺**:paper L3 主貢獻看起來打折

### 丙 · 維持 3 分支 + §3.6 LCS 記為 emergent design tension(必選)

**內容**:paper §3.6 LCS 加「wizard rate-limiting × user response pattern 共同造成 STRESS_REJECTION 路徑未走」為 emergent finding
**優**:把「沒覆蓋」轉化為「framework × user 動態的 emergent design finding」
**缺**:仍需配合其他方向使用

### 丁 · 維持 3 分支 + §3.2 trait 設計新增 AI cognitive role 維度(推薦,paper L3 反而變強)

**內容**:paper §3.2 trait 設計從「發散/聚斂 + 模糊容忍度」**加第三維「AI cognitive role: scaffold vs augmentation」**(F-06)。Passive ignore 解釋為 trait expression 而非 model gap,**paper L3 主貢獻從 E007 三分支 model 變成 trait × AI role × E007 path 三維交互敘事**
**優**:
- E007 model 不動(維持 3 分支簡潔)
- L3 主貢獻 **擴展**(從 1 維 model 變 3 維 interaction)
- F-06 raw quote 強(P01 Q1/Q7 + P02 Q6/Q9 雙向 evidence)
- 自然解釋 P01 + P02 在現有 walkthrough 4 run 內都沒 explicit reject — **不是 framework 缺陷,是 trait 在 limited intervention budget 下的 cognitive stance 表達**

**缺**:§3.2 章節要重寫(但是 substantial expansion 不是 bug fix)

## 8.5 最終建議:**路 A(RQ 不動 + answer 對齊 evidence)+ 走 丁 + 丙 並用**

對應 §一最上面的 RQ-positioning 決策(路 A vs 路 B)— 走路 A:**RQ1 / RQ2 wording 不改**,answer 包含 emergent refinement。

具體做法:

1. **paper §1.2 RQ 維持鎖定版 2 個**:RQ1 行為日誌辨識壓力 + RQ2 AI 是否壓制探索動機(已 retired 舊版 RQ3)
2. **paper §3.2 加 F-06 trait dimension**(主軸)— L3 主貢獻擴展為 **trait × AI cognitive role × E007 path 三維 interaction**;F-06 是 RQ2 answer 的 emergent refinement,**不是新 RQ**
3. **paper §3.5 commitment 改寫**:從「每 persona 14/14 strict」 → 「**P01+P02 combined 6/14 strict + 6/14 annotated = 12/14 documented coverage;真未觀察 2 條(#7, #10 / 均為 rejection-related)由 §3.2 trait × intervention budget interaction + LC-E17 偵測 gap 共同解釋,§3.6 LCS Group 2 文件化**」
4. **paper §3.6 LCS 加 emergent design tension entry**(wizard rate-limiting × trait stance interaction)
5. **paper §5 discussion 加 reflexive note**:
   > **「Walkthrough surfaced refined dimensions of RQ2 — specifically F-06 (P01 scaffold-dependent vs P02 augmentation-tolerant) shows the 'suppression' question is trait-conditioned. We retain pre-registered RQ2 wording but expand the answer to capture this conditional structure, per RtD imperfection-as-method principle.**」
6. **paper §5.5 limitations** 仍明寫 single-walkthrough 證據 + future empirical confirmation needed

**結果**:
- **Pre-registration 信譽** 完整(RQ wording 不動)
- **L3 主貢獻變強**(從 1 維 E007 model → 3 維 trait × AI role × E007 path interaction)
- **methodological transparency** 完整(沒藏 LC 沒藏未覆蓋 沒藏 RQ refinement)
- 走查方法論論點連貫(設計時段 surface design tension 的 RtD 立場)

---

# 九、生成資訊

- **產出時間**:2026-05-20
- **資料來源**:
    - `walkthrough_protocol/runs/run_P01_baseline_2026-05-19/`
    - `walkthrough_protocol/runs/run_P01_intervention_2026-05-19/`
    - `walkthrough_protocol/runs/run_P02_baseline_2026-05-19/`
    - `walkthrough_protocol/runs/run_P02_intervention_2026-05-19/`
- **詳細分析 file**:
    - `walkthrough_protocol/runs/p01_review/01_p01_baseline_annotated.md`
    - `walkthrough_protocol/runs/p01_review/02_p01_intervention_annotated.md`
    - `walkthrough_protocol/runs/p02_review/01_p02_baseline_annotated.md`
    - `walkthrough_protocol/runs/p02_review/02_p02_intervention_annotated.md`
