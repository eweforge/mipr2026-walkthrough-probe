# P01 Baseline 走查事後標註(Batch 1 + 2)

**Run:** `run_P01_baseline_2026-05-19`
**日期:** 2026-05-19 凌晨 03:08–03:13(7 分 30 秒)
**Persona:** P01(聚斂思考 + 低模糊容忍)
**Condition:** baseline(無 AI 介入)
**標註者:** researcher(2026-05-20)
**標註方法:** log 行為 signature × 訪談 cognitive recall 三角驗證

---

## TL;DR(一句話總結)

系統 FSM 只記到 4 個狀態轉移,看起來 P01 整 run 都很平靜。但 log 行為 + 訪談對照之後發現,**phase 2 那段(220–450s)user 實際上進入了 FAILURE + FRUSTRATION 樣態整整 4 分多鐘**,系統沒抓到的原因是:

1. trigger 閾值是從前一場景(鎖螺絲)沿用,**不適合 SC02-EC 認知任務**(LC-E08)
2. 「no_input 偵測」**把 backspace 排除在 input 之外**,user 狂改 justification 時被誤判為發呆(LC-E09)

---

## 一、走查基本資料

| 項目 | 值 |
|---|---|
| 開始 | 02:58:34 |
| 結束 | 03:13:24(450 秒 / 7 分 30 秒)|
| Phase 1 時長 | 220 秒 |
| Phase 2 時長 | 230 秒 |
| 產出便利貼數 | 8 個(內容 2–6 字)|
| Phase 2 最終挑選 | 3 個 + 1 個曾選後取消 |
| Justification 寫了 | 3 個 |
| 開過 reference | 1 次(170s,dwell 77ms,**不到 8s qualifying 閾值**)|

---

## 二、FSM 自動記錄結果(4 條)

| 時間 | 狀態變化 | 觸發原因 |
|---|---|---|
| 33s | BASELINE → STRESS_HESITATION | E002 開始 dwell 超過 3 秒 |
| 220s | STRESS_HESITATION → BASELINE | phase 1→2 邊界 reset |
| **300s** | BASELINE → STRESS_HESITATION | **E002 no_input dwell 超 30 秒(此筆有問題,見 LC-E09)** |
| 450s | STRESS_HESITATION → TIMEOUT_OR_FAIL | user 按 end run |

→ 系統「以為」P01 整段只進過 HESITATION 一個 stress sub-type,沒進過 FAILURE / FRUSTRATION。

---

## 三、Phase 1(0–220s)實際發生什麼

### 段落 1.1 · 33–170s · 持續嘗試但每張都掙扎

**Log 證據:**
- 5 個 note_create
- 7 個 note_text_commit(都是短內容,2–6 字)
- 3 個 backspace_burst
- FSM 全程標 STRESS_HESITATION(沒進過 FAILURE)

**為什麼系統沒抓到 FAILURE:**
- E003 trigger:「5 分鐘 window 內 net 增長 < 10 字 → 判 stuck」
- 但 137 秒內累積 25+ 字(8 張 × 平均 3 字),**過 10 字閾值** → 系統判「沒卡」
- 實際 user 每張 note **都在掙扎寫出 2-3 字**,系統看 aggregate 看不到 micro-struggle

**訪談證據:**
- Q4:「我只想到,安靜、植物、音樂、簡單環境佈置、乾淨的桌子和電腦就**不知道還有什麼了**」
- → 主觀上已經 stuck,看 5 個 note 想第 6 個想不出來

**🖋 Manual annotation #1:**
- **FSM 自動:** STRESS_HESITATION
- **Researcher 三角驗證:** STRESS_HESITATION + STRESS_FAILURE-equivalent(部分 ✓)
- **理由:** behavior 樣態符合 FAILURE 概念(持續產出但每張掙扎),FSM 因為閾值校準誤差沒抓

### 段落 1.2 · 170s · 開 reference 啟發

**Log 證據:**
- ref_open at 170s,前面只 dwell 77ms(不到 8s qualifying 閾值)
- 30 秒後產生新 note(200s text_commit len 3)

**訪談證據:**
- Q4:「**好奇點點看,然後幫助我想到了椅子跟光線的問題**,不然我只想到...就不知道還有什麼了」

**🖋 Manual annotation #2:**
- **FSM 自動:** 沒任何轉移(不到 E005 觸發條件)
- **Researcher 三角驗證:** BASELINE → ACTIVE_OBSERVATION 部分 ✓
- **理由:** 量化條件不到(只 1 個 ref,dwell 77ms),但訪談明確 confirm「**user 認知上使用 reference 啟發新發想**」= 部分 ACTIVE_OBSERVATION cognitive function

---

## 四、Phase 2(220–450s)實際發生什麼 — 這段最豐富

### 段落 2.1 · 226–340s · 寫 2 個 justification,**累積挫折起點**

**Log 證據:**
- 114 秒內共 **15 次 backspace burst**(前 53 秒 3 次 + 後 61 秒 12 次)
- 2 個 justify_commit(37 字 + 32 字)
- 刪改頻率從每 18 秒一次升到每 5 秒一次 — **挫折累積的 signature**

**為什麼系統沒抓到 FRUSTRATION:**
- E004 trigger 需要「2 次 E003 stuck + 1 個 emotion signal」
- E003 一次都沒觸發(同樣是 net_growth 閾值問題,LC-E08)
- emotion_signal 三類(rapid_retry / large_delete / type_then_cancel)的閾值都是鎖螺絲場景沿用 — SC02-EC 短內容下都不觸發:
  - rapid_retry 用 Levenshtein 比相似度,**短文字「相似」判定失效**
  - large_delete 要刪掉 session 80%,**短 note 單次刪 1-3 字遠不到**
  - type_then_cancel 要 ≥5 字撤銷,**便利貼 burst 多 1-3 字**

**🖋 Manual annotation #3:**
- **FSM 自動:** BASELINE(整段)
- **Researcher 三角驗證:** STRESS_FAILURE → STRESS_FRUSTRATION ✓(full)
- **理由:** 115 秒密集修改 + 刪改頻率上升 = E004 「累積挫折」概念符合,FSM 因 LC-E08 多 cascade 沒觸發

### 段落 2.2 · 300s · LC-E09 — 系統判錯

**Log 證據:**
- 294s:user 才剛 backspace 過(-2 字)
- 300s:FSM 觸發「no_input dwell 超 30 秒 → HESITATION」
- → 系統認為「沒輸入」,但 user 6 秒前才在刪字

**問題原因:**
- `no_input_hesitation_seconds` 偵測**只算 productive keystroke**(新加字),**把 backspace 排除**
- 結果:user 狂改的時候,系統以為他在發呆

**🖋 Manual annotation #4:**
- **FSM 自動:** 觸發 E002_no_input → HESITATION(此筆**錯誤觸發**)
- **Researcher 三角驗證:** 不對。實際 user 在 backspace-heavy 修改期,**不是 no_input**
- **理由:** LC-E09 — `no_input` 邏輯應該把 deletion 計為 input

### 段落 2.3 · 340–380s · **UX-induced workaround,非 cognitive frustration**(2026-05-20 修正)

> ⚠️ **解讀更正:** 初版我把這段標為「最強 FRUSTRATION 證據(decision paralysis)」,後經 Q7 完整訪談對照重建,**確認本段為 UX-induced substitution,非 cognitive frustration**。

**真實 storyline(Q7 self-report × log 對照):**

- User 心中 Phase 2 top 3 = **安靜、環境光、椅子**(Q7)
- 實際成功挑選 = **安靜、環境光、乾淨的桌子**(Q2 selection order)
- **原因:椅子 note 點不下去 → 找語意鄰近替代**

**Log × Q7 對照表(2026-05-20 root-cause 確認後):**

對照 Q1 創建順序(安靜、植物、音樂、簡單環境佈置、乾淨的桌子、電腦、環境光、椅子),9537(201s,最後一個)= **椅子**:

| 時間 | 動作 | note id | 訊號 | 解讀 |
|---|---|---|---|---|
| 226s | 選 | 5557 | 安靜 | 第 1 挑 ✓ |
| 275s | 選 | 7864 | 環境光 | 第 2 挑 ✓ |
| 整 run | (沒任何事件)| **9537** | **椅子(LAST 創建)** | **🚨 完全 click 不下去 — LC-E11 真實 bug**(editingId guard 阻擋,handleNoteClick 早 return)|
| 356-374s | cycle | 5745 / 6932 | 電腦 / 簡單環境佈置 | **椅子點不到,試替代品** |
| 380s | 選定 | **23** | **乾淨的桌子** | **椅子的語意鄰近替代品**(Q7「連動到跟椅子有關」)|

→ Q7「**椅子點不下去**」**字面意思就是 click 真的沒生效**(因為 LC-E11)。User 看到沒框框出現是因為 handleNoteClick 在第一行 `editingId === note.id` 早 return,沒呼叫 setNotes,React 沒 re-render。

**情緒(frustration)存在無疑,三層證據:**
- **行為層:** 點不到椅子之下 24 秒試 3 個替代品 cycle
- **訪談層:** 60 分鐘後仍精確 recall 心中 top 3 跟替代邏輯
- **方法論層:** Q7 prompt 是「出乎意料的事」— user 篩選後**選擇填這件** = emotional weight 留存

**這個 frustration 也不算 paper §3.4 E004 STRESS_FRUSTRATION:**

| | E004(canonical)| 此 case |
|---|---|---|
| 來源 | 累積 cognitive struggle(任務內在難度)| **Code bug**(handleNoteClick editingId guard)|
| 機制 | 認知超載 → 情緒爆發 | 預期動作執行失敗 → 強迫 workaround |

→ **不能 conflating** cognitive cascade 跟 implementation gap cascade。

**🖋 Manual annotation #5(2026-05-20 修正版):**
- **FSM 自動:** STRESS_HESITATION(從 300s 錯誤觸發遺留)
- **Researcher 三角驗證:** **Code-bug-induced frustration(LC-E11 implementation gap,非 E004)**
- **FSM 14 轉移覆蓋:** 不算 (FAILURE → FRUSTRATION) 一條 — 不能用 implementation gap 充 cognitive cascade
- **算什麼:** **P01 convergent trait 的 emergent surfacing** — 椅子點不到 → 找語意鄰近 → 乾淨的桌子。這個 coping pattern 對應 P01 「找對的答案直接動手」trait monologue。**bug 意外驗證了 P01 enactment fidelity,但 final selection 不能讀為純 trait expression**
- **方法論立場:** Bug 我們**沒當下中斷修**,保留為 walkthrough 自然觀察(RtD imperfection-as-method 立場)。但 paper §3.6 框架定位是 **implementation gap 而非 stimulus failure**(與 LC-E02 不同) — 詳見 §七 LC-E11 entry

### 段落 2.4 · 380–438s · 持續修改寫第 3 個 justification

**Log 證據:**
- 58 秒內 **10 次 backspace burst**
- 2 個 justify_commit(9 字 → 30 字,先寫了刪掉重寫)
- burst 頻率每 5.8 秒一次

**訪談證據:**
- Q1 整段:「**想不到還有什麼了,回答完後就進入下一個階段**」(終結感)

**🖋 Manual annotation #6:**
- **FSM 自動:** STRESS_HESITATION(同樣是 300s 遺留)
- **Researcher 三角驗證:** STRESS_FRUSTRATION ✓ (sustained)
- **理由:** 58 秒密集修改 + 重寫 — frustration 持續到 session end

---

## 五、訪談對照總表

| 訪談題 | 答案 | 對應 log 段落 |
|---|---|---|
| Q1 | 「想不到還有什麼了,回答完後就進入下一個階段。」 | 整 phase 1 stuck + 380-438s 終結感 |
| Q2 | 「光線會影響做事情的時間並且能夠影響專注度及眼睛問題」 | 226-275s 第 1 個 justification |
| Q3 | (modality 沒換) | — |
| Q4 | 「好奇點點看,然後幫助我想到了椅子跟光線的問題,不然我只想到...就不知道還有什麼了」 | 170s ref_open + phase 1 整段 stuck |
| Q5 | (FSM 沒觸發 stuck_episode,Q5 沒問)| — |
| Q6 | 「睡眠比較不充足,熬夜居多,**會覺得很心煩**」 | **trait baseline,非 task-induced** — 不算 FRUSTRATION 證據 |
| Q7 | 「Phase 1 寫完便利貼之後，進入 Phase 2 我原先的前三名是安靜、環境光、椅子，但是我發現**椅子我點不下去**，於是我就只好找相近的寫下去**連動到跟椅子有關**。」 | **340-380s segment 的 ground truth** — UX-induced substitution(見段落 2.3 修正 + LC-E11)|

---

## 六、系統 vs 實際 對比(修正版)

| 維度 | FSM 自動 | researcher 三角驗證 |
|---|---|---|
| 進過 STRESS_HESITATION | ✓(33s, 300s 兩段)| ✓(33s 真;300s 那筆是 LC-E09 誤判)|
| 進過 STRESS_FAILURE | ✗ | ✓(33-170s + 226-340s,researcher-annotated)|
| 進過 STRESS_FRUSTRATION(cognitive,E004)| ✗ | ✓(226-340s 持續修改 + 380-438s 持續修改 — 認知 cascade signature)|
| 進過 UX-induced frustration(emergent,非 E004)| ✗ | ✓(340-380s 椅子點不下去 + Q7 self-report)|
| 進過 ACTIVE_OBSERVATION | ✗ | 部分 ✓(170s 弱訊號)|

---

## 七、發現的 LC(code + UX)

### LC-E08 · trigger threshold 校準錯(carryover from 前場景)
- E003 stuck-episode 用「5 分鐘 window net_growth < 10 字」判 stuck — SC02-EC 短便利貼任務累積過閾值
- emotion_signal 三類 detector(rapid_retry / large_delete / type_then_cancel)在 SC02-EC 短內容下都不觸發
- **影響:** E003 → E004 cascade 在 SC02-EC 永遠不會啟動
- **修復方向(future iteration):** 改 per-note micro-cycle metric,而非 session-level cumulative

### LC-E09 · no_input 偵測排除 deletion
- 300s 那筆 FSM 觸發是錯誤的 — user 6 秒前才剛 backspace
- `no_input` 邏輯只看 productive keystroke,**把 deletion 排除在 input 外**
- **影響:** Backspace-heavy 修改期會被誤判為 no_input → 觸發錯的 HESITATION
- **修復方向:** `no_input` 應該計入 deletion event

### LC-E11 · Phase 2 中**最後創建的便利貼完全 click 不下去**(2026-05-20 root-cause 重新確認)

> ⚠️ **解讀大幅修正:** 初版我寫「click 註冊但 0.85-3s 內自動取消」,後來改成「UX 直覺問題」。**Review 後最終確認:不是 toggle cycle,不是直覺問題,是真實 code bug — phase 1 → 2 邊界沒 clear `editingId`**。

**真實 cause(code-level state lifecycle bug):**
- Phase 1 創建新 note 或 focus textarea 時,`editingId` 被設成那個 note.id
- **沒有任何 code 在 phase 1→2 邊界 clear `editingId`**
- Phase 2 進來時 `editingId` 還停在 phase 1 最後 edit 的 note id
- `handleNoteClick` 第一行 `if (editingId === note.id) return` → 那個 note(就是 user 最後創建的)點下去**立刻 return,什麼都不做**

**Smoking gun(P01 baseline log):**
- Q1 順序顯示 user 創建 8 個 note,**第 8 個是「椅子」= note 9537**(201s 創建,phase 1 最後一個)
- 整個 P01 baseline log 中,**9537 的 select 事件 = 0**(完全沒被選成功過)
- 之前以為的 5745 cycle 不是 LC-E11 本體,**是 user 找椅子替代品的 attempt**(電腦、簡單環境佈置、乾淨的桌子之間 cycle)

**Q7 self-report:** 「**椅子點不下去**...只好找相近的」 — 字面意思就是 click 真的沒生效。User 看到的「沒框框出現」就是因為 handleNoteClick 早 return,setNotes 沒呼叫,re-render 沒發生

**修法(已實作 2026-05-20):**
```js
// Before
const handleNoteClick = (note: StickyNote) => {
    if (phase !== 2) return;
    if (editingId === note.id) return;  // ← 移除這條
    ...toggle 邏輯
};

// After
const handleNoteClick = (note: StickyNote) => {
    if (phase !== 2) return;
    // editingId 屬 phase 1 語意,phase 2 不該檢查
    ...toggle 邏輯
};
```

**嚴重程度:** **高** — 此 bug 直接污染 phase 2 selection 資料(user 心中 top 3 被 forced 替代成 final 3 picks)。Paper §4 selection analysis 必須揭露此 substitution 來源於 bug,不是純認知 trait 表達

**方法論立場修正:** 此 LC 是 **code bug 不是 stimulus failure** — 跟 LC-E02(圖像 render 失敗,本質上不影響流程,user 自願「一鏡到底」保留)不同。LC-E11 是「使 user 無法表達真實意圖」的 implementation gap。RtD imperfection-as-method 仍適用(我們**沒當下中斷修**,保留為 walkthrough 自然觀察),但 paper §3.6 框架定位是 implementation gap 而非 stimulus failure

### LC-E_AFFECT_TAXONOMY_GAP(概念缺口)
- 現行 FSM affect taxonomy 全部 cognitive-load oriented(HESITATION / FAILURE / FRUSTRATION / REJECTION 都假設情緒來源是 task 難度)
- **沒有 UX-friction 來源的 affect 類別** — 走查 surfaced 這個分類缺口
- **修復方向(paper §3.5 設計反思):** 未來 iteration 可增加 affect taxonomy 第二維度 — 「來源」(cognitive load / environmental friction)

---

## 八、對 paper 的意義

- **RQ2 Standard B(FSM 14 轉移覆蓋):** P01 baseline 部分,FSM-strict 是 2 條(HESITATION 進 + 出);researcher-annotated 加上 FAILURE(cognitive)+ ACTIVE_OBSERVATION-partial。**不把 UX-induced frustration 充 E004**(避免 conflating)
- **§3.6 LCS emergent:** 加 LC-E08(threshold)、LC-E09(no_input)、LC-E11(click bug)、LC-E_AFFECT_TAXONOMY_GAP(概念)
- **§3.5 FSM 設計反思:** 多個 LC 顯示 SC02-EC 認知任務跟前場景(物理機械)的行為樣態差異;且**affect taxonomy 需要納入 UX 來源維度**
- **§4 P01 行為敘事:** 必須揭露 phase 2 selection 包含 UX-induced substitution(椅子 → 乾淨的桌子);P01 trait「**找語意鄰近替代品**」反而在 UX bug 中得到 emergent enactment 驗證
- **§5.5 limitations:** trigger threshold 校準 + UX bug retain 為 method 兩件事都明寫

---

## 九、Imperfection-as-method · 統合立場

本研究採 RtD 範式,**不假設系統完美**,而是以**「不完美 stimulus 對 cognitive flow 的影響」**為 emergent data 來源。

走查過程中遇到三類不完美:

### 9.1 LC-E02 · 圖像參考 render 失敗(P01 intervention,非本 file 範圍)
- bug 在 P01 baseline 已發現
- User 選擇「一鏡到底」維持 ecological validity,**不中斷修系統**
- User cognitive response(P01 intervention Q4「發慌」)→ 變成「失去預期 stimulus 時的焦慮反應」資料

### 9.2 LC-E11 · 椅子 note 點不下去(2026-05-20 root-cause 確認為 code bug,**不是 stimulus failure**)
- **真實 cause**:phase 1→2 邊界沒 clear `editingId`,導致 last-created note 在 phase 2 的 handleNoteClick 早 return
- P01 baseline 椅子(9537,LAST 創建)**全程 0 個 select 事件** — user 真的 click 不到
- **已實作 code fix(2026-05-20)**:移除 phase 2 的 editingId guard
- **方法論立場修正:** 不算 stimulus failure(因為使 user 無法表達真實意圖,不是「不完美 stimulus 對 cognitive flow 影響」)。但 RtD 保留 bug 為 walkthrough 觀察的立場仍適用 — final selection 變成 forced substitution 是 valid emergent data
- User 採取兩個 coping 行為:
  - **行動:** 找語意鄰近替代品(椅子 → 乾淨的桌子)
  - **語言:** Q7 self-report 完整描述心中 top 3、bug 過程、替代邏輯
- → P01 convergent + semantic-association trait 的 **emergent enactment** 仍成立(只是要說明 selection 受 bug 影響)

### 9.3 LC-E_AFFECT_TAXONOMY_GAP(原版從 LC-E11 衍生,2026-05-20 重新確認仍成立)
- FSM 現行 affect taxonomy 假設情緒皆來自 cognitive load
- LC-E02(stimulus failure)+ LC-E11(implementation gap)兩條都 surface 出 **「affect 也可來自 environmental friction / implementation gap」** 的概念缺口
- → §3.5 設計反思 + future iteration item

### 9.4 RtD 立場一句話(2026-05-20 修正)

> **走查保留 LC-E02(stimulus failure)與 LC-E11(implementation gap)不修不洗;LC-E11 雖然事後確認是 code bug,但走查當下我們選擇不中斷,保留為自然觀察。User 對 friction 的 coping 行為與 self-report 為 paper §4 主要素材。設計者主觀性集中於「**決定 bug 不修**」這個 protocol decision,符合 §3.1 designer-as-research-instrument 立場。**

→ **不完美是 data,不是 noise**。Paper §3.6 + §5.5 兩處都需要明寫此立場,避免 reviewer 將 LC 誤讀為實驗瑕疵。**LC-E02 跟 LC-E11 分屬不同子類**(stimulus failure vs implementation gap),paper §3.6 應該分開列。
