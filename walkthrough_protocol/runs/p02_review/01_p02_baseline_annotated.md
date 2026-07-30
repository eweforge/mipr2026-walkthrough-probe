# P02 Baseline 走查事後標註(Batch 5 + 6)

**Run:** `run_P02_baseline_2026-05-19`
**日期:** 2026-05-19 晚上 21:29–21:54(25 分鐘)+ 訪談 ~12 分鐘
**Persona:** P02(發散思考 + 高模糊容忍)
**Condition:** baseline(無 AI 介入)
**標註者:** researcher(2026-05-20)
**標註方法:** log 行為 signature × 訪談 cognitive recall 三角驗證

---

## TL;DR(一句話總結)

這個 run 是 paper §3.2 **P02 trait「發散 + 高模糊容忍 + 高 strategy_diversity + 高 observation_preference」最強單一驗證**:

- Phase 1 跑了 **21 分鐘**(P01 baseline 才 3.7 分鐘,**長 5.7 倍**)
- **33 次 modality switch**,用過 text / sketch / diagram 三種(P01 baseline 是 0 次)
- **7 個 reference 全部是 qualifying**(dwell > 8 秒)(P01 baseline 只 1 個,且不 qualifying)
- 產出 12 個 note(P01 是 8 個)
- FSM 第一次觸發 `fluent_input_recovery` 跟 `sustained_fluent_success_loose`(P01 全 4 run 都沒看過)

但同時 surface 出 **2 個新 LC**:
- **LC-E13(新)**:E005 trigger 的「window keystroke < 5」條件對 P02 過嚴 — P02 是「邊看邊做」(打字活躍 + ref open 多),系統假設「active observation = 純看不做」擋住 ✗
- **LC-E14(新)**:FSM phase 2 的「first_keystroke」邏輯只認 printable / Enter,**不認 selection 跟 backspace**,phase 2 早段 user 已活躍 147 秒,FSM 才在 1411s 觸發 E001(false-fire HESITATION)

加上 **LC-E11 reconfirmed**(P02「按不了」對應 4860「有窗戶可以看出去室外」LAST 創建,**跟 P01 baseline 9537 椅子完全同 root cause** — phase 1→2 邊界沒 clear editingId,last-created note 永遠 click 不到。2026-05-20 已實作 code fix)。

---

## 一、走查基本資料

| 項目 | 值 |
|---|---|
| 開始 | 21:29:23 |
| 結束(session)| 21:54:42(1519 秒 / 25 分鐘)|
| Phase 1 時長 | **1264 秒(21 分鐘)** — P01 baseline 是 220 秒,**5.7 倍** |
| Phase 2 時長 | 255 秒(4.3 分鐘)|
| 產出便利貼數 | 12 個 |
| Phase 2 挑選 | 3 個(任務量多寡、空間大、良好的採光)+ 1 次失敗嘗試(疑似有窗戶的 note)|
| Justification 寫了 | 3 個(48 / 12 / 88 字)+ 1 個 0 字失敗 commit |
| 開過 reference | **7 次,全 qualifying**(dwell:13–85 秒)|
| Modality 切換次數 | **33 次**(text / sketch / diagram 三種都用)|

---

## 二、FSM 自動記錄結果(8 條)

| 時間 | 狀態變化 | 觸發 | 備註 |
|---|---|---|---|
| 113s | BASELINE → STRESS_HESITATION | E002 dwell 超過 3 秒 | P02 113s 才開始打字(P01 是 33s)|
| 330s | **STRESS_HESITATION → BASELINE** | **fluent_input_recovery** | **P01 全 4 run 沒看過此 trigger** |
| 960s | **BASELINE → AMUSEMENT_SUCCESS** | **sustained_fluent_success_loose** | **P01 全 4 run 沒看過此 trigger**;`loose` 代表「有 modality switch / emotion signal,不是純 flow,但仍累積夠多 fluent windows」 |
| 1264s | AMUSEMENT_SUCCESS → BASELINE | phase_boundary_reset | phase 1→2 |
| 1289s | **BASELINE → AMUSEMENT_SUCCESS**(再次)| sustained_fluent_success_loose | phase 2 也很快累積 fluent windows |
| **1411s** | **AMUSEMENT_SUCCESS → BASELINE → STRESS_HESITATION** | **auto_route + E002_pre_expression_dwell_exceeded** | **LC-E14 false fire(見段落 6.6)** |
| 1519s | STRESS_HESITATION → TIMEOUT_OR_FAIL | session_end | — |

→ **這個 run 是 P02 trait 的 FSM 強訊號**:多走 `fluent_input_recovery` + `sustained_fluent_success_loose`,P01 完全沒看過。

---

## 三、Phase 1(0–1264s, 21 分鐘)實際發生什麼

### 段落 3.1 · 0–52s · **pre-engagement 但已開 ref**(P02 trait 第一個訊號)

**Log 證據:**
- 開頭 viewport_change
- 52s:**第 1 個 ref_open**(dwell 52 秒,qualifying)
- **這時 user 還沒打過任何字**

**訪談證據(Q4):**
- 「**我當下看完後覺得可以把環境區分成人、事、物**」 → ref_open 直接 trigger 概念分類

**🖋 Researcher 觀察:**
這是 P02 trait 最早的 surface 點。**P02 開場就先觀察 reference,不急著動手** — 高 observation_preference + 低 strategy_diversity 預期下的「先看再做」signature。P01 baseline 33 秒就直接動手,完全相反。

### 段落 3.2 · 52–107s · **第 1 次 modality switch 還沒打字就發生**

**Log 證據:**
- 107s:第 1 個 modality switch:text → diagram
- 仍然 0 keystroke

**🖋 Researcher 觀察:**
P02 第一個「動作」不是打字,**是換 modality** — 用 diagram 來思考。P02「策略多樣性」trait 從第一個動作就 surface。

### 段落 3.3 · 107–113s · 終於開始嘗試 diagram

**Log 證據:**
- 113s:FSM 觸發 E002 HESITATION(因為 113 秒沒有 keystroke 達閾值)

### 段落 3.4 · 113–222s · **HESITATION 中 modality 連環切換 6 次**

**Log 證據:**
- 6 個 modality switch 在 text ↔ diagram 之間
- 開始有 note_create

**訪談證據(Q3):**
- 「**用打字的我不好發想,但是用圖表,我覺得圖表跟草圖是一樣的,都是可以用畫的,用畫的時候,我發現我腦中的想法與聯想會比較多,再將其寫進文字當中**」

**🖋 Researcher 觀察:**
這個答案是 paper §4 E006「strategy_diversity」最強 raw quote — user 明確 self-report **「圖表 → 聯想多 → 再轉文字」的策略路徑**。FSM 標 HESITATION 但 user 行為是「策略嘗試」不是停滯。**HESITATION 標籤對 P02 不夠精確 — 應該說「策略探索期」**。

### 段落 3.5 · 222–290s · 第 2 個 qualifying ref open

**Log 證據:**
- 290s:2nd ref_open(dwell 78 秒,qualifying)
- FSM 仍在 HESITATION

**🖋 Researcher 觀察(LC-E10 重現):**
此時 qualifying_ref_browse_count = 2,**已達 E005 strict trigger 條件**,但 FSM 在 HESITATION,**state-gated 不允許 ACTIVE_OBSERVATION 從 HESITATION 入** — LC-E10 跟 P01 intervention 一樣的問題。

### 段落 3.6 · 290–330s · FSM 終於 recover

**Log 證據:**
- 330s:FSM 觸發 `fluent_input_recovery` → STRESS_HESITATION → BASELINE
- **P01 全 4 run 沒看過此 trigger**

**🖋 Researcher 觀察:**
P02 持續產 note + commit,累積到 FSM 判定「input 流暢恢復」,觸發 HESITATION→BASELINE 的 fluent 恢復 transition。**這個 trigger 在 code 裡寫了但 P01 從沒讓它 fire**,因為 P01 input rate 不夠高。

### 段落 3.7 · 330–709s(~6 分鐘)· BASELINE 長 productive 期

**Log 證據:**
- 大量 note_create + text_commit + modality switch
- 此段 FSM 維持 BASELINE

### 段落 3.8 · 709–866s · **5 個 qualifying ref 集中爆發 — LC-E10 + LC-E13 雙擋**

**Log 證據:**
- 709s / 715s / 734s / 783s / 866s **5 個 ref_open 全 qualifying**(dwell 11–85 秒)
- FSM 在 BASELINE

**為什麼 FSM 沒抓 E005 ACTIVE_OBSERVATION:**

E005 完整 trigger 條件:
- ✓ state = BASELINE
- ✓ qualifying_ref_browse_count ≥ 2(已達 5 個!)
- ✗ **window keystroke_count < 5**(P02 同時在打字,遠超 5)

→ **LC-E13(新):**「low keystroke」前提假設「active observation = 純看不做」,排除「邊看邊做」這種 P02 trait 典型行為。

**訪談證據(Q4):**
- 「**我當下看完後覺得可以把環境區分成人、事、物**」 — 具體 cognitive transformation,清楚證明 active observation cognitive function

**🖋 Manual annotation #1(LC-E10 + LC-E13 雙擋):**
- **FSM 自動:** BASELINE 整段
- **Researcher 三角驗證:** **BASELINE → ACTIVE_OBSERVATION ✓ full**(5 個 qualifying refs + Q4 explicit transformation recall)
- **不算 strict 觸發**:FSM 因 keystroke threshold 設計擋住,**反映 SC02-EC 認知任務中「active observation」概念跟 P01 trait 預設的 "pure observation"(不打字)有本質差異**

### 段落 3.9 · 866–960s · 持續 productive 累積到 AMUSEMENT

**Log 證據:**
- 960s:FSM 觸發 `sustained_fluent_success_loose` → BASELINE → AMUSEMENT_SUCCESS
- **P01 全 4 run 沒看過此 trigger**

**🖋 Researcher 觀察:**
P02 累積足夠 fluent windows + 有 modality switch / emotion signals(`loose` quality)→ FSM 判定 sustained 流暢 → AMUSEMENT_SUCCESS。

**重要:這條路徑不是 E007c**(E007c 需要 intervention accept),是「**純 sustained 流暢 → 成功**」這條 alternative path。P01 因為 input rate 不夠高,根本沒走過這條。

### 段落 3.10 · 960–1264s(~5 分鐘)· AMUSEMENT_SUCCESS 期 + 寫到累

**Log 證據:**
- 持續 productive

**訪談證據(Q1):**
- 「想到覺得差不多了...雖然還可以絞盡腦汁,但是我覺得可以了,就按了下一步」

**🖋 Researcher 觀察:**
P02 phase 1 終止是「**主觀差不多了**」(不是「卡住所以放棄」),這跟 P01「想不出來」的終止理由本質不同。**P02 終止是「自我滿意」,P01 終止是「無能為力」** — 對應 trait 的 cognitive 動機差異。

### 段落 3.11 · 1264s · phase boundary

**Log 證據:**
- FSM: AMUSEMENT_SUCCESS → BASELINE
- phase_transition fired

**訪談證據(Q1 後半):**
- 「**因為在 diagram 時,不小心按到 clear,沒有緩衝導致我刪除之前所畫的**,不過最後會覺得可以進入下一階段是因為覺得差不多了」

**🖋 Researcher 觀察:**
LC-E03(SketchCanvas clear 沒緩衝)再次浮現,**對 phase boundary timing 有部分影響** — user 自陳「按到 clear 失去畫的東西 + 覺得差不多了」雙重原因。這跟 imperfection-as-method 立場一致:bug 留下變成「外加 cognitive 壓力導致提早決定 transition」的 data。

---

## 四、Phase 2(1264–1519s, 4.3 分鐘)實際發生什麼

### 段落 4.1 · 1264–1282s · phase boundary + 18s 思考

### 段落 4.2 · 1282–1303s · **2242 selection 嘗試失敗(非 LC-E11)**(2026-05-20 修正)

> ⚠️ **解讀大幅修正:** 原版我把此段標為「LC-E11 變體 b」並推測 click handler 衝突。Review 後重新比對 note 創建順序確認:**真正 LC-E11 受害者是 4860「有窗戶可以看出去室外」(LAST 創建,12th),log 中 0 個 select 事件**(跟 P01 9537 椅子同模式)。2242 的 select-then-unselect 是 **user 試寫 justification 失敗放棄**,跟 LC-E11 無關。

**1282-1303s 真實 storyline(2242 自律程度,4th 創建):**
- 1282s:選 2242 → select 事件 fire 成功(因為不是 last-created,沒被 editingId guard 擋)
- 1282–1299s:17 秒 user 在 justification panel 打字
- 1299s:-11 chars backspace(刪掉打的 11 字)
- 1299s:justify_commit len=0(離開觸發 commit,文字已刪光)
- 1300s:unselect 2242
- 1303s:選 7244(換 note)

→ user **寫不出來放棄**,跟 click bug 無關。

**真正的 LC-E11 受害者:**

| Note | 創建順序 | 訊號 | Phase 2 select 事件 |
|---|---|---|---|
| **4860** | **12th(LAST)** | **有窗戶可以看出去室外** | **0**(完全沒有任何 select 事件,跟 P01 9537 椅子同 pattern)|

**Q7 self-report 對照:**
- 「**我發現我最後一個文字的便利貼是有窗戶可以看出去室外(應該是)按不了**」 — 字面完全對應 4860 真的 click 不到

→ P02 也是 LC-E11 同 root cause(editingId guard 卡住 last-created note),**不是另一個變體**。「變體 b」假設取消。

**對 paper §4 影響:** 跟 P01 baseline 一樣,**user 心中 top 3 ≠ 實際 phase 2 final 3**(雖然 P02 沒明說心中 top 3 是哪幾個,但 LC-E11 仍可能影響 P02 真實 selection intent)。

### 段落 4.3 · 1303–1356s · 寫 7244 的 48 字 justification(2 burst)

### 段落 4.4 · 1356–1380s · 寫 4523 的 12 字 justification(1 burst)

### 段落 4.5 · 1380–1411s · **選 618 + 5 次 backspace,但 FSM 還沒認帳**

**Log 證據:**
- 1380s:選 note 618(良好的採光)
- 1386–1410s:**5 次 backspace burst**(24 秒內)
- 注意:FSM 仍在 AMUSEMENT_SUCCESS,沒 transition

**🖋 Researcher 觀察:**
從 1264s 進 phase 2 以來,user 已經:
- 4 個 note_select
- 3 個 note_unselect
- 8 個 backspace_burst
- 3 個 justify_commit(2 個非零)

但 FSM **沒觸發任何「user 在 express」的判定** — 因為 E001/E002 邏輯只認 printable keystroke。

### 段落 4.6 · **1411s · LC-E14(新)— FSM 異常觸發**

**Log 證據(連續 3 個事件 in 1 ms):**
- 1411s:E001_engagement,trigger_event = "first_keystroke",**char = '\n'(Enter)**
- 1411s:fsm_transition `auto_route_via_baseline_for_E002_pre_expression_dwell_exceeded`
- 1411s:fsm_transition `E002_pre_expression_dwell_exceeded`
- → **AMUSEMENT_SUCCESS → BASELINE → STRESS_HESITATION**

**為什麼這是 bug:**

FSM 的「first_keystroke」邏輯**只認 printable / Enter**,**不認 selection 跟 backspace**。所以 user 從 1264s 進 phase 2 以來 147 秒的活動(4 selects + 8 backspaces + 3 commits),FSM 全部當作「沒輸入」。

直到 user 在 1411s 按了 Enter(寫 618 的 88 字 justification 過程中換行),FSM 才認為「user 才剛開始輸入」 → E001 觸發 → 但因為 phase 2 已過 147 秒 > E002 dwell threshold 3 秒 → **立刻 false-fire E002 HESITATION**。

**這是另一個 carryover 錯誤(類似 LC-E09)** — 「expression」概念對 phase 1 + 物理任務適用,對 phase 2 + 認知任務不適用。

**🖋 Manual annotation #2(LC-E14 — FSM mis-fire):**
- **FSM 自動:** AMUSEMENT → BASELINE → HESITATION(此筆**完全錯誤**)
- **Researcher 三角驗證:** user 此時不是 HESITATION,而是 **STRESS_FAILURE / FRUSTRATION-equivalent**(寫 88 字 justification 重度修改中)
- **修復方向(LC-E14):** E001 / E002 邏輯應該認 `note_select` + `note_justify_commit` + `backspace_burst` 為 expression activity

### 段落 4.7 · 1411–1517s · 寫 618 重度修改 88 字(10 burst)

**Log 證據:**
- 106 秒內 **10 個 backspace_burst**(平均每 10.6 秒一次)
- 最後 commit 88 字 — **所有 P01/P02 run 中最長的單一 justification**

**🖋 Researcher 觀察:**
這是 cognitive frustration 真正 surface 的時段。User 為了寫好「良好的採光」justification 反覆修改 15 次,最後寫成 88 字。FSM 標 HESITATION(因 1411s false fire),**標籤錯**。

**🖋 Manual annotation #3:**
- **FSM 自動:** STRESS_HESITATION(來自 LC-E14 false fire)
- **Researcher 三角驗證:** **STRESS_FAILURE / STRESS_FRUSTRATION-equivalent(cognitive 來源)**
- **理由:** 106 秒 15 次 burst(15 = 段 4.5 5 次 + 段 4.7 10 次) + single justification 寫到 88 字 — classic cognitive cascade

### 段落 4.8 · 1519s · session end

---

## 五、訪談對照總表

| Q | Quote | 對應 log 段落 | 重要性 |
|---|---|---|---|
| **Q1** | 「想到覺得差不多了...在 diagram 時,**不小心按到 clear**,沒有緩衝導致我刪除之前所畫的,不過最後會覺得可以進入下一階段是因為**覺得差不多了**」 | 3.10 + 3.11 段 | **P02 終止理由 = 「主觀滿意」 + LC-E03 部分影響** |
| **Q2** | 「我當下在思考任務量的多寡會取決遠端的時長...」 | Phase 2 第 1 挑「任務量多寡」 | 顯示 P02 cognitive depth 在挑選時 |
| **Q3** | 「**用打字的我不好發想,但是用圖表...我發現我腦中的想法與聯想會比較多,再將其寫進文字當中**」 | 3.4 段 modality switch cluster | **P02 E006 strategy_diversity 最強 raw quote** |
| **Q4** | 「**我當下看完後覺得可以把環境區分成人、事、物**」 | 3.1 + 3.8 段 ref opens | **P02 E005 active_observation 最強 raw quote**(明確 cognitive transformation)|
| Q6 | 「實驗環境外有其他人說話的聲音...我覺得不會影響太大,因為我還是覺得我盡量的把一切都列出來了,**休息一下我覺得我還能繼續延伸可能性**」 | trait baseline 觀察 | P02 strong endurance for divergent thinking |
| **Q7** | 「1. **在 diagram 時,不小心按到 clear,沒有緩衝**(卡控)導致我刪除之前所畫的。 2. 進入階段二時,**我發現我最後一個文字的便利貼是有窗戶可以看出去室外(應該是)按不了**。」 | 段 3.11(LC-E03)+ 段 4.2(LC-E11b)| **2 個 UX bug self-report 強證** |

---

## 六、系統 vs 實際 對比

| 維度 | FSM 自動 | researcher 三角驗證 |
|---|---|---|
| 進過 STRESS_HESITATION | ✓✓(113s 真 + 1411s LC-E14 false fire)| ✓(113s 真;1411s 是錯誤標籤,實際是 FAILURE)|
| 進過 STRESS_FAILURE | ✗ | ✓(段 4.7 寫 618 justification 重度修改)|
| 進過 STRESS_FRUSTRATION(cognitive)| ✗ | ✓(段 4.5+4.7 累積 15 burst single-justification)|
| 進過 ACTIVE_OBSERVATION | ✗ | **✓ full**(段 3.8 五個 qualifying refs + Q4 explicit transformation)|
| 進過 AMUSEMENT_SUCCESS | ✓✓(960s + 1289s 兩次)| ✓ |
| fluent_input_recovery 觸發 | ✓(330s)| **P01 完全沒觸發** |
| sustained_fluent_success_loose 觸發 | ✓✓(960s + 1289s) | **P01 完全沒觸發** |

**P02 baseline 結算:5 strict transitions + 3 researcher-annotated / 14**

---

## 七、發現的 LC(P02 baseline 新加 + reconfirmed)

### LC-E11 reconfirmed in P02 baseline(2026-05-20 root-cause 確認為**同一個 code bug**,「變體」假設取消)
- 真實 cause:phase 1→2 邊界沒 clear `editingId`,last-created note 在 phase 2 click 全 fail
- P02 baseline 受害者:**4860(有窗戶可以看出去室外,12th LAST 創建)** — 全 run 0 個 select 事件
- 跟 P01 baseline 9537(椅子,8th LAST 創建)同 pattern
- **Q7「按不了」明確 self-report 對應**
- 之前推測的「變體 b」(2242 select-then-unselect)經 review 確認 **不是 LC-E11**,而是 user 寫 justification 失敗放棄
- **已實作 code fix(2026-05-20)**:`handleNoteClick` 移除 phase 2 的 editingId guard
- 詳見 P01 baseline file §七 LC-E11 entry(同 root cause + fix)

### LC-E13 · E005 trigger 的「window keystroke < 5」對 P02 trait 過嚴(新)
- E005 完整 trigger:state=BASELINE + qualifying_ref ≥ 2 + window keystroke < 5
- P02 baseline 段 3.8:5 個 qualifying refs 但 user 同時在打字,keystroke > 5
- **「keystroke < 5」前提預設「active observation = 純看不做」,排除「邊看邊做」**
- → 修復方向:E005 trigger 移除 keystroke 上限,只看 qualifying ref count + state

### LC-E14 · FSM phase 2「first_keystroke」邏輯排除 selection / backspace(新)
- E001 engagement 「first_keystroke」trigger 只認 printable / Enter
- 不認 `note_select` / `backspace_burst` / `note_justify_commit`(phase 2 主要動作)
- P02 baseline phase 2 開始 147 秒後 user 按 Enter,FSM 才 false-fire E002 HESITATION
- → 修復方向:E001/E002 phase 2 必須認 selection + commit + backspace 為 expression activity

### LC-E03(已知)+ phase boundary timing interaction
- Q1 self-report:LC-E03(clear 沒緩衝)**對 phase 1 終止時機有部分影響**
- 跟 imperfection-as-method 立場一致 — bug 留下變 emergent data

### LC-E08 / LC-E09 / LC-E10 / LC-E_AFFECT_TAXONOMY_GAP
跟 P01 review file 共用 — 詳見 `runs/p01_review/`

---

## 八、對 paper 的意義

- **§3.2 P02 trait 行為訊號驗證:** raw 數據強烈成立(modality 33 vs P01 0,ref 7 vs P01 1,note 12 vs P01 8,phase 1 時長 5.7x)
- **§3.4 E005 / E006 raw quote:** Q3 modality switching + Q4 categorization 是 paper §4 寫作直接可用 raw quotes
- **§3.5 FSM 反思:**
  - P02 走出 `fluent_input_recovery` + `sustained_fluent_success_loose` 兩條 P01 沒走過的 transition,**框架完整性增強**
  - LC-E10 + LC-E13 + LC-E14 三個 detection gap 顯示 FSM trigger 設計**默許 P01-like trait 的活動模式**(打字少 + 觀察純粹),對 P02-like trait(邊看邊做 + 大量 selection)結構性偏差
- **§3.6 LCS emergent:** 加 LC-E13 + LC-E14 + LC-E11(P02 變體 b)
- **§4 P02 行為敘事:** P02 phase 1 = 21 分鐘 exploration + Q3+Q4 cognitive justification quote 寫作主軸
- **§5.5 limitations:** FSM trigger 設計對不同 trait 的偏差是 future iteration item

---

## 九、Imperfection-as-method 延伸(同 P01 file §九 + §十一)

P02 baseline 此 run 保留三類 imperfection:

### 9.1 LC-E03(SketchCanvas clear 無緩衝)
- 在 phase 1 中段觸發,影響 phase 1 終止 timing(Q1 self-report)
- 此 LC 留下,變成「外加 cognitive 壓力對 phase boundary decision 影響」data

### 9.2 LC-E11(2026-05-20 root-cause 確認為**同一個 code bug**)
- 真實 cause:phase 1→2 邊界沒 clear `editingId`
- P02 baseline 受害者:4860(有窗戶,LAST)— 全 run 0 個 select 事件
- 跟 P01 baseline 9537(椅子,LAST)完全同模式 — 不是「變體」
- 已實作 code fix
- 留下變成「user friction coping」+ 「forced substitution 影響 final selection」data

### 9.3 LC-E13 + LC-E14(FSM detection gap)
- 不是用戶看得到的 bug,是 FSM 觀察 layer 的盲點
- **意外效果**:讓 paper §3.5 設計反思有具體 raw evidence(FSM trigger 對 trait 的偏差是 emergent finding 而非 a priori assumption)

### 9.4 RtD 立場一句話

> 此 run 的價值不在「P02 完美 enactment」,而在「**P02 trait 在 raw output 強烈成立 + 同時 FSM 三個 detection gap surface 出來**」。Walkthrough 既 validate framework(P02 raw 行為 = trait 預期)又 expose framework gap(trigger 設計對 trait 偏差)— **這個雙重 outcome 是 RtD 範式的 ground truth**。
