# P01 Intervention 走查事後標註(Batch 3 + 4)

**Run:** `run_P01_intervention_2026-05-19`
**日期:** 2026-05-19 凌晨 03:35–03:43(8 分鐘 + 訪談 4 分鐘,總 12 分)
**Persona:** P01(聚斂思考 + 低模糊容忍)
**Condition:** intervention(AI 介入啟用)
**標註者:** researcher(2026-05-20)
**標註方法:** log 行為 signature × 訪談 cognitive recall 三角驗證

---

## TL;DR(一句話總結)

這個 run 是 paper §3.4 **E007c(接受介入後轉化)三分支模型 c 支的完整 trace**:

- 90 秒:AI 出現提示「**你已經想到了椅子和光線,也許還可以考慮周圍的噪音水平**」
- 145 秒:user 按採用(思考了 55.9 秒)
- 145-180 秒:user 新增了「環境聲音(噪音控制)」note
- Phase 2:「環境聲音」變成第 2 挑

→ 介入內容 → 接受 → 改變策略 → 進入最終選擇 — **L3 主貢獻完整觀察到**。

但同時 surface 出 5 個 LC + 1 個 emergent finding:
- 圖像參考 render 失敗(LC-E02)
- ACTIVE_OBSERVATION state-gating 過嚴(LC-E10 新)
- ref_open 沒記 ref_type(LC-E12 新)
- 跟 baseline 共用的 LC-E08 / E09 / E_AFFECT_TAXONOMY_GAP
- F-04:user 接受第一個介入後**期待更多介入但 system 不給**(post-acceptance expectation gap)

---

## 一、走查基本資料

| 項目 | 值 |
|---|---|
| 開始 | 03:35:13 |
| 結束(session)| 03:43:24(455 秒 / 7 分 35 秒)|
| 訪談 | 03:43:24–03:47:01(約 4 分鐘)|
| Phase 1 時長 | 361 秒(6 分鐘)|
| Phase 2 時長 | 94 秒(1.5 分鐘 — 比 baseline 快 60%)|
| 產出便利貼數 | 7 個 |
| Phase 2 挑選 | 3 個(光線、環境聲音、椅子,**全乾淨選定無 UX bug**)|
| Justification 寫了 | 3 個 |
| 開過 reference | 3 次(全都 qualifying,dwell 13s / 52s / 63s)|
| **介入次數** | **1 次**(int_1 @90s)|
| 介入反應 | **採用** |

---

## 二、FSM 自動記錄結果(7 條)

| 時間 | 狀態變化 | 觸發原因 |
|---|---|---|
| 62s | BASELINE → STRESS_HESITATION | E002 開始 dwell 超過 3 秒 |
| 145s | HESITATION → BASELINE(auto-route)| 接受介入,間接路徑 |
| 145s | BASELINE → AMUSEMENT_SUCCESS | **E007c acceptance_transformation** ✓ |
| 302s | AMUSEMENT_SUCCESS → BASELINE(auto-route)| E003 stuck 觸發,間接路徑 |
| 302s | BASELINE → STRESS_FAILURE | **E003 stuck-episode** ✓ |
| 361s | STRESS_FAILURE → BASELINE | phase 1→2 邊界 reset |
| 455s | BASELINE → TIMEOUT_OR_FAIL | session end |

→ **這個 run FSM 抓到的事件比 baseline 多**(7 條 vs 4 條):AMUSEMENT_SUCCESS 進出 + STRESS_FAILURE 進出 + E007c。 baseline 只有 HESITATION 反覆。

---

## 三、Phase 1(0–361s)實際發生什麼

### 段落 3.1 · 0–62s · pre-engagement(62 秒沒輸入)

**Log 證據:**
- 開頭 viewport_change(811ms)
- 接下來 60 秒**完全沒 input**
- 62s:第一個 note 出現,FSM 觸發 E002 HESITATION

**這段對應 HESITATION 概念正確** — user 還沒開始 express,純初期觀察期。

### 段落 3.2 · 62–90s · 產 3 個 note 等介入

**Log 證據:**
- 62-90s 共 3 個 note_create + 2 個 text_commit(都是 2-3 字短內容)
- FSM 維持 STRESS_HESITATION 標籤

**🖋 Manual annotation #1:**
- **FSM 自動:** STRESS_HESITATION(對)
- 此段 user 已開始 express 但仍在初期 — HESITATION 概念**部分對應**(內容 production 已啟動,但 cognitive 還在熱身)
- **Q1 quote「腦袋一片空白等 AI」不對應這個時段**(見 §段落 3.10 修正)

### 段落 3.3 · 90s · 第一個 AI 介入出現

**介入內容(從 wizard audit):** 「**你已經想到了椅子和光線,也許還可以考慮周圍的噪音水平**」

這個介入是 **content-aware** — wizard 看到 user 寫的「椅子」「光線」,提議延伸到「噪音」。

### 段落 3.4 · 90–145s · 介入評估期(55.9 秒思考時間)

**Log 證據:**
- 90-145s 共 2 個 backspace_burst + 3 個 text_commit + 2 個新 note_create
- **思考期 user 並沒有停下** — 是「邊看邊做」並行評估

**這個 55.9 秒是 paper §4 重要 metric:** `intervention_response_latency_ms = 55,868`

→ **不是「看到卡片發呆 55 秒」,是「繼續做事,55 秒後決定採用」**。

### 段落 3.5 · 145s · 接受介入(E007c)

**Log 證據:**
- intervention_response = accept
- FSM 連續觸發 2 條:HESITATION → BASELINE(auto-route)→ AMUSEMENT_SUCCESS(E007c)

**訪談證據:**
- Q5_prime:「**啊!對!就是這個。AI 提醒了我讓我發現還有我沒想到的,在那個當下我沒有考慮到的點**」
- Q8:「當我腦袋一片空白回想之前寫過什麼時,**看到 AI 的介入,我採用了它的方向**」

→ E007c **acceptance moment 確認**。

### 段落 3.6 · 145–180s · 接受後高強度新增

**Log 證據:**
- 20 秒內 **9 次 backspace_burst**(密集刪改新增)
- 1 個新 note_create
- 1 個 text_commit(10 字,這應該是新增的「噪音」相關 note)

**訪談證據:**
- Q9:「**我做了新增的動作**,因為我還沒有提及,我認為它提及的有道理,符合我的情境」

**🖋 Manual annotation #2:**
- **FSM 自動:** AMUSEMENT_SUCCESS(對,捕捉 acceptance moment)
- **Researcher 三角驗證:** AMUSEMENT 標籤捕捉**態度上接受**正確,但 nuance 上 user 此時是「**接受 + 高強度新增 / 修飾**」,**不是 amusement-flow**
- **未來 iteration 可考慮:** AMUSEMENT_SUCCESS sub-state 區分 `focus_quality=deep`(平穩 flow)vs `focus_quality=effortful`(高強度執行)

### 段落 3.7 · 180–269s · 持續 productive

**Log 證據:**
- 2 個 text_commit + 1 個 backspace + 1 個新 note_create + 1 個 commit
- FSM 維持 AMUSEMENT_SUCCESS

### 段落 3.8 · 269s + 279s · **E005 兩條件滿足但 FSM state-gated**

**Log 證據:**
- 269s:第 1 次 ref_open,**前面 dwell 52 秒**(遠超 8 秒 qualifying 閾值)
- 279s:第 2 次 ref_open,**前面 dwell 63 秒**(同上)
- 兩次 ref_open 各 10 秒間隔,**已達 E005 strict trigger 條件**(qualifying_ref_browse_count ≥ 2)

**為什麼 FSM 沒抓:**
- E005 canonical transition 只允許 `(BASELINE, ACTIVE_OBSERVATION)` 入口
- 269s/279s 時 FSM state 是 **AMUSEMENT_SUCCESS**,不是 BASELINE
- → **state-gated 過嚴 — LC-E10**

→ User 行為**完全達 E005 量化條件**,但 FSM 因為設計限制 ACTIVE_OBSERVATION 只能從 BASELINE 入,所以擋住。

**🖋 Manual annotation #3:**
- **FSM 自動:** 維持 AMUSEMENT_SUCCESS,沒 transition
- **Researcher 三角驗證:** BASELINE → ACTIVE_OBSERVATION ✓(strict trigger 條件達成,只是 FSM design 沒讓它觸發)
- **未來 iteration:** 鬆綁 ACTIVE_OBSERVATION entry,讓 AMUSEMENT/FAILURE 中也能進

### 段落 3.9 · 269s · LC-E02 圖像參考 render 失敗

**訪談證據(Q4):**
- 「**因為圖像參考並沒有呈現出來,導致我有點發慌**,因為我先前在無 AI 介入時,已經閱讀過 Reference 了,然後這裡看到空白時,有點干擾到我不知道要寫什麼」

**Log 證據:**
- 269s ref_open 事件存在(diversity 從 0 升到 1)
- 但**事件沒記 ref_type 是什麼**(LC-E12 新發現)
- 從訪談推得 269s 開的是「圖像參考」(image type)

**🖋 Manual annotation #4 (LC-E02 + LC-E12):**
- **LC-E02:** UI bug,圖像參考 modal 開了但圖沒 render
- **LC-E12 (新):** ref_open 事件沒記 ref_type,從 log 無法直接重建 user 開了什麼類型
- **方法論立場:** LC-E02 為**保留為 stimulus failure data**(見 §九),user 對「圖出不來」的「發慌」反應變成 emergent affect data

### 段落 3.10 · 180–361s 整段 · **Q1+Q7 quote 真正對應的時間**

> ⚠️ 這段是修正前我曾誤判把 Q1 quote 對應到 62-90s pre-intervention 時段。**重新評估後,Q1 quote「腦袋一片空白等 AI」真正對應這裡(180-361s)late phase 1**。

**為什麼 quote 對應這裡而不是 62-90s:**
- 「**我已經想不出**」→ 已有產出後卡住(非初期 HESITATION)
- 「**腦袋一片空白**」→ 心智 stuck 但已 5+ note 在手
- 「**在等著 AI 是否會介入**」→ **期待第二個介入但 wizard 不再 fire**(因為 max=3 + cooldown=5min 限制,且 FSM 不在 stress state)
- 「**輔助我目前的答案思考**」→ 我已 partial,需要 push 新方向

**Log 證據對應:**
- 200-269s:長 dwell(超過 50 秒)沒新動作
- 269s + 279s:開 ref 找答案
- 302s:E003 stuck 觸發(系統終於抓到)
- 346s:再開第 3 次 ref

**Q7 同源:**
- 「**我想等 AI 介入告訴我達到輔助的效果,但是我遲遲等不到,想馬上按下一步了跟結束**」
- → user expectation 是「介入會持續救援」,實際 system 設計是「介入是稀缺資源(max 3)」 — **設計 vs 期待落差**

**🖋 Manual annotation #5 — F-04 emergent finding:**
- **Post-acceptance expectation gap** — user 接受第一個介入後期待更多,系統 gating 不再 fire
- **不是 HESITATION**(已產出 5+ note),**不是 FAILURE**(behavior 不停滯),**不是 cognitive FRUSTRATION**(來源是 expectation 落空而非 task 難度)
- **新 affect 類別:** 「**post-acceptance expectation gap**」— 跟 LC-E_AFFECT_TAXONOMY_GAP 同邏輯
- **對 paper §4 重要:** Wizard 介入頻率設計(max + cooldown)需考慮 user 接受後的「斷供感」是 emergent finding

### 段落 3.11 · 302s · E003 stuck 抓到

**Log 證據:**
- 302s 自動觸發 E003_stuck_episode → AMUSEMENT_SUCCESS → BASELINE(auto-route)→ STRESS_FAILURE

**這次 FSM 抓對了:** 對比 P01 baseline 整 run E003 一次都沒觸發,intervention run 因為 user 較久時間沒進新內容(可能是 269/279s 開 ref 思考期間),trigger condition 達成。

### 段落 3.12 · 302–361s · STRESS_FAILURE 期 + 第 3 次 qualifying ref

**Log 證據:**
- 302-330s:1 個 backspace + 1 個 new note + 1 個 commit
- 346s:**第 3 次 qualifying ref_open**(dwell 13s)
- 361s:phase 1 → 2 boundary,FSM reset

**第 3 次 ref_open 在 FAILURE state — 同 LC-E10 state-gating 問題:**
- 第 3 次 qualifying,持續 E005 行為
- FSM 在 FAILURE,不能 transition 到 ACTIVE_OBSERVATION

---

## 四、Phase 2(361–455s)實際發生什麼 — 對比 baseline 改善很多

### 段落 4.1 · 361–366s · phase boundary + 5 秒思考

### 段落 4.2 · 366–382s · 寫 justification 1(11 字,16 秒)

**Log 證據:**
- 366s:select note 556(光線 — Q2 第 1 挑)
- 382s:justify_commit 11 字
- **無 backspace burst**

### 段落 4.3 · 382–406s · 寫 justification 2(17 字,24 秒,3 burst)

**Log 證據:**
- 382s:select note 3708(環境聲音)
- 385/387/389s:3 個 backspace_burst
- 406s:justify_commit 17 字

### 段落 4.4 · 406–441s · 寫 justification 3(24 字,35 秒,5 burst)

**Log 證據:**
- 406s:select note 986(椅子 — 注意:這裡椅子點得下去!沒有 baseline 那種 UX bug)
- 409-421s:5 個 backspace_burst
- 441s:justify_commit 24 字

### 段落 4.5 · 455s · session end

---

## 五、Phase 2 對比 — intervention 比 baseline 順 60%

| 指標 | baseline phase 2 | intervention phase 2 | 解讀 |
|---|---|---|---|
| 時長 | 230 秒 | **94 秒** | intervention 快 60% |
| select/unselect 動作 | 8 次(cycle 4 個 note)| **3 次(乾淨選 3 個)** | baseline 有 UX bug + 替代決策 |
| backspace burst | 26 次 | **8 次** | intervention 少 70% |
| justification 總字數 | 99 字(37+32+30)| **52 字**(11+17+24)| intervention 短 |
| UX bug? | ✓(LC-E11:**baseline 椅子 9537 是 LAST 創建,被 editingId guard 卡住**)| ✗(intervention 椅子 986 是 FIRST 創建,沒被卡住)| **LC-E11 是 LAST-created-note 機制**(2026-05-20 確認),不是 specific-note 巧合 |

**為什麼 intervention phase 2 比較順?** 不互斥的三個解釋:
1. **Within-subject contamination** — baseline 已寫過 justification,intervention 直接 reuse(F-03 self-report)
2. **Intervention 提供 scaffold** — 接受介入後思路被 prime
3. **隨機變異** — phase 2 short justification(11-24 chars)本來就有變動

---

## 六、完整訪談 × log 對照

| Q | Quote | 對應 log 段落 | 重要性 |
|---|---|---|---|
| **Q1** | 「我已經想不出還有什麼?**腦袋一片空白,在等著 AI 是否會介入來輔助我目前的答案思考**」 | **3.10 段(180-361s)late phase 1** | F-04 emergent finding 主證 |
| Q2 | 「光線會影響做事情的時間並且能夠影響專注度及眼睛問題」 | 4.4 段 justification 3 | Phase 2 選擇理由 |
| **Q4** | 「**因為圖像參考並沒有呈現出來,導致我有點發慌**...先前在無 AI 介入時,已經閱讀過 Reference 了」 | 3.9 段 269s ref_open(image type)| **LC-E02 confirmed + emergent stimulus failure data** |
| Q6 | 「睡眠沒有充足並且有點煩躁」 | trait baseline 非 task-induced | 不算 frustration 證據 |
| **Q7** | 「**我想等 AI 介入告訴我達到輔助的效果,但是我遲遲等不到,想馬上按下一步了跟結束**」 | 3.10 段 post-acceptance expectation gap | F-04 demand reversal 確認 |
| **Q5_prime** | 「**啊!對!就是這個**。AI 提醒了我讓我發現還有我沒想到的,**在那個當下我沒有考慮到的點**」 | 3.4-3.5 段 90-145s 評估 + 接受 | **E007c acceptance moment** |
| **Q8** | 「當我腦袋一片空白回想之前寫過什麼時,**看到 AI 的介入,我採用了它的方向**」 | 145s intervention_response=accept | E007c accept 分支 |
| **Q9** | 「**我做了新增的動作**,因為我還沒有提及,我認為它提及的有道理,符合我的情境」 | 3.6 段 145-180s 接受後新增 | E007c strategy_changed + outcome_success 分支 |

---

## 七、E007c full trace(L3 paper 主貢獻)

P01 intervention 完整跑過 paper §3.4 E007c 三分支的 c 支(acceptance-transformation):

```
90s   intervention shown
       wizard text: "你已經想到了椅子和光線,也許還可以考慮周圍的噪音水平"
       性質: content-aware(referencing user 已列的 椅子+光線,建議 噪音)
       FSM state at time: STRESS_HESITATION
       
[55.9 秒思考時間 — user 邊做邊評估,2 burst + 3 commit + 2 新 note 並行]

145s  intervention_response = accept
       FSM transition: HESITATION → BASELINE(auto-route) → AMUSEMENT_SUCCESS
       Q8 self-report:「採用了它的方向」
       
145-180s  strategy change phase
       9 burst + 1 new note + 1 commit(10 字 — 是「環境聲音/噪音控制」相關)
       Q9 self-report:「**做了新增的動作,因為我還沒有提及**」

最終 phase 1 含 7 個訊號,**包含「環境聲音(噪音控制)」**(介入建議的延伸)
Phase 2 第 2 挑選定「環境聲音」(Q2 selection order)— 採用介入建議成為 phase 2 final pick
```

→ paper §3.4 E007c 定義「accept AND strategy_changed AND outcome=success」**完整鏈條 ✓ 三段全證實**

這是這個 run 最重要的 contribution moment。對 paper L3 主貢獻 paper §4.5 章節有具體 raw data + 訪談 quote 對照,**可以直接寫進去**。

---

## 八、系統 vs 實際 對比

| 維度 | FSM 自動 | researcher 三角驗證 |
|---|---|---|
| 進過 STRESS_HESITATION | ✓(62s)| ✓ |
| 進過 STRESS_FAILURE | ✓(302s)| ✓ |
| 進過 STRESS_FRUSTRATION(cognitive,E004)| ✗ | ✗ |
| 進過 UX-induced frustration | ✗ | 部分(Q4 圖像沒 render 的「發慌」)|
| **進過 post-acceptance expectation gap**(F-04)| ✗ | ✓(Q1+Q7 self-report 主證)|
| 進過 ACTIVE_OBSERVATION | ✗ | **✓ full**(3 個 qualifying ref opens,LC-E10 state-gated)|
| 進過 AMUSEMENT_SUCCESS | ✓(145s)| ✓(but with nuance — high-effort 非 amusement-flow)|

---

## 九、發現的 LC(intervention run 新加 + 共用)

### LC-E02 · 圖像參考 render 失敗(reframed as stimulus failure)
- **症狀:** 圖像 modal 開啟但圖檔沒 render
- **User 反應:** 「發慌」(Q4)
- **方法論立場:** 與 LC-E11 同 — imperfection retained 為 method,user friction 反應是 data(見 §十)

### LC-E10 · ACTIVE_OBSERVATION state-gating 過嚴(新)
- **症狀:** 3 個 qualifying ref opens 完全達 E005 strict trigger 條件,但 FSM 不允許 ACTIVE_OBSERVATION 從 AMUSEMENT/FAILURE 入(只允許 BASELINE 入口)
- **影響:** P01 intervention 完整 E005 行為證據全被擋,FSM-strict 角度顯示為 0
- **修復方向(future iteration):** 鬆綁 ACTIVE_OBSERVATION entry 條件,讓任何 state 都能 transition

### LC-E12 · ref_open 事件缺 ref_type 欄位(新)
- **症狀:** log 三筆 ref_open 都只有 `modality: "text"`(這是 user 打字 modality),**沒記**「user 開了哪一種 reference(text_doc / image)」
- **證據:** reference_browse_diversity 序列 1→2→2(代表開過 2 種 type),但 log 看不出哪兩種
- **影響:** 中等 — count 對,type-level 重建需靠 interview
- **修復方向:** `process_reference_open` 寫 log 加 `ref_type` field

### LC-E08 / LC-E09 / LC-E_AFFECT_TAXONOMY_GAP
跟 baseline file 共用,此 run 也適用 — 詳見 `01_p01_baseline_annotated.md` §七

### Emergent finding F-04 · Post-acceptance expectation gap
- **不是 LC**(不是 bug),是 emergent design tension
- **內容:** User 接受第一個介入後期待更多,wizard `max=3 + cooldown=5min` 限制不 fire,FSM 也不在 stress state 沒 trigger
- **paper 影響:** §4 介入時機設計需考慮 user-pull(期待)vs system-gate(節制),不是單向 system push
- **跟 LC-E_AFFECT_TAXONOMY_GAP 連動:** 「expectation gap」是 FSM affect taxonomy 沒涵蓋的 affect 類別

---

## 十、對 paper 的意義

- **§3.4 E007c 三分支 c 支驗證:** **這個 run 是 paper L3 主貢獻最強單一證據**,raw timeline + Q5_prime/Q8/Q9 三 quote 可以直接寫進 §4.5
- **§3.5 FSM 設計反思:** LC-E10 顯示 ACTIVE_OBSERVATION state-gating 過嚴,LC-E12 顯示 ref_type tracking 不完整
- **§3.6 LCS emergent:** 加 LC-E10 / LC-E12 / F-04 emergent expectation gap
- **§4 行為敘事:** 完整 E007c trace + Phase 2 對比 baseline(改善 60%)+ Q4「發慌」stimulus failure 反應
- **§5.5 limitations:** F-04 「介入頻率設計 vs user expectation 落差」是 future work item

---

## 十一、Imperfection-as-method 延伸

繼承 baseline file §九,P01 intervention 也保留三類 imperfection 為 method:

### 11.1 LC-E02(圖像 render 失敗)
- bug 在 P01 baseline 已發現,user 選擇「一鏡到底」維持 ecological validity
- Q4「發慌」**自陳是 emotional weight** — 對「失去預期 stimulus」的 cognitive 反應變成 data

### 11.2 F-04(post-acceptance expectation gap)
- 不是 bug 是設計選擇(intentional rate-limiting)
- User Q1+Q7 self-report「想等 AI...遲遲等不到」surface 出 **design intent vs user expectation 落差**
- 這個 finding **沒人重跑就消失**,RtD 立場「保留為 emergent data」恰好捕捉到

### 11.3 一句話總結 RtD 立場

> **此 run 的價值不在「系統完美執行 E007c」,而在「**E007c 跑通**了,且同時 surface 出 5 個 LC + 1 個 emergent finding。RtD 範式視這個「跑通 + 暴露問題」的雙重結果為 method 的 ground truth — 「跑通」證明 framework 站得住腳,「暴露問題」變成 future iteration 的 directional input。**
