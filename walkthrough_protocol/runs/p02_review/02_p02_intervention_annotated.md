# P02 Intervention 走查事後標註(Batch 7 + 8)

**Run:** `run_P02_intervention_2026-05-19`
**日期:** 2026-05-19 晚上 23:00–23:14(14 分 18 秒)+ 訪談 ~6 分鐘
**Persona:** P02(發散思考 + 高模糊容忍)
**Condition:** intervention(AI 介入啟用)
**標註者:** researcher(2026-05-20)
**標註方法:** log 行為 signature × 訪談 cognitive recall 三角驗證

---

## TL;DR(一句話總結)

這個 run **不是 paper E007 model 必須擴展的證據**(原版誤判,review 後修正),而是 **surface 出 paper §3.2 trait 設計缺一個關鍵維度** — F-06 **AI cognitive role**(P01 視 AI 為 scaffold / P02 視 AI 為 augmentation)。

1. **int_1(89s)被 user accept,觸發 E007c**(任務量多寡 → 介入建議休息時間 → user 聯想到蕃茄時鐘,新增 note)
2. **int_2(722s phase 2)觸發,user 完全沒按任何 button,直接繼續做完 phase 2** — 不是 model 漏抓,**是 P02「AI as optional augmentation」trait 的具體 enactment**

新發現:
- **F-06(新,paper-grade)**:**P01 vs P02 對 AI 的 cognitive role 認知傾向不同** — P01 scaffold-dependent(沒 AI 時焦慮的可能性較大,Q1/Q7 self-report),P02 augmentation-tolerant(沒 AI 仍能繼續延伸)。是 paper §3.2 兩極端 trait 設計**新增的第三維度**。**對 UX 失敗的 affect 強度也對應**:P01 較高(「發慌、干擾」措辭),P02 較低(「介面反應問題居多」冷靜列舉)
- **F-05(新)**:P02 trait 在 baseline vs intervention **表現顯著不同**(baseline 33 次 modality switch / 7 個 qualifying ref / 21 分鐘 exploration → intervention **0 次 / 1 個 / 10.7 分鐘 efficient enumeration**)— F-03 cognitive contamination 的具體 trait-level enactment
- **LC-E14 reconfirmed**:phase 2 first_keystroke 邏輯漏 selection/backspace,P02 baseline 1411s 跟此 run 695s 同 bug
- **LC-E16(新)**:訪談 Q5_prime/Q8/Q9 只 cover int_1,**int_2 完全沒被訪談問到**
- **原 LC-E15(passive ignore as model gap)降格** — 改解釋為 F-06 trait expression,paper E007 三分支 model **不需擴展到 4 分支**

---

## 一、走查基本資料

| 項目 | 值 |
|---|---|
| 開始 | 23:00:24 |
| 結束(session)| 23:14:42(858 秒 / 14 分 18 秒)|
| Phase 1 時長 | 644 秒(10.7 分鐘)— 比 baseline 短 49% |
| Phase 2 時長 | 214 秒(3.6 分鐘)|
| 產出便利貼數 | **21 個**(比 baseline 12 個 + 75%)|
| Phase 2 挑選 | 3 個乾淨選定(任務量多寡、環境味道、沉浸式 — **沒 UX bug**)|
| Justification 寫了 | 3 個(26 + 21 + 23 字 = **70 字**,比 baseline 148 字少一半)|
| 開過 reference | 4 次(**僅 1 個 qualifying**,baseline 是 7 個全 qualifying)|
| Modality 切換次數 | **0 次** ⚠️(baseline 是 33 次)|
| **介入次數** | **2 次**(int_1 @89s,int_2 @722s)|
| **介入反應** | int_1:accept @135s;int_2:**完全沒回應** |

---

## 二、FSM 自動記錄結果(6 條)

| 時間 | 狀態變化 | 觸發 | 備註 |
|---|---|---|---|
| 74s | BASELINE → STRESS_HESITATION | E002 dwell 超過 3 秒 | — |
| 135s | HESITATION → BASELINE(auto-route)→ AMUSEMENT_SUCCESS | **E007c_acceptance_transformation** ✓ | user accept int_1 |
| 644s | AMUSEMENT_SUCCESS → BASELINE | phase_boundary_reset | phase 1→2 |
| **695s** | BASELINE → STRESS_HESITATION | E002 dwell 超過 3 秒(**LC-E14 false fire**)| 跟 baseline 1411s 同 bug |
| 858s | HESITATION → TIMEOUT_OR_FAIL | session_end | — |

→ 整 run **沒看到 fluent_input_recovery / sustained_fluent_success_loose**(baseline 各觸發 1+2 次)— 因為 E007c 直接從 HESITATION 跳到 AMUSEMENT,跳過了 BASELINE 累積 fluent windows 的路徑。

---

## 三、Phase 1(0–644s, 10.7 分鐘)實際發生什麼

### 段落 3.1 · 0–50s · pre-engagement

**Log 證據:**
- 50 秒沒任何 keystroke

### 段落 3.2 · 50s · **第 1 個 qualifying ref_open**(跟 baseline 同樣開場 pattern)

**Log 證據:**
- ref_open @50s,dwell 50 秒,qualifying

**訪談證據(Q4):**
- 「**讓我回想一下原先剛剛稍早前 45 分鐘,我寫了什麼?從而刺激我把剛剛的東西寫下來,然後繼續發想**」

**🖋 Researcher 觀察:**
P02 兩個 run 開場都是「先看 ref 再動手」trait pattern。但這次 Q4 self-report 明確說是「**用 ref 回憶 baseline 內容**」 — 直接證明 cognitive contamination(F-03)在 P02 intervention 開場就 active。

### 段落 3.3 · 74s · E002 HESITATION 觸發

### 段落 3.4 · 74–89s · 早期 note 嘗試

**Log 證據:**
- 部分 note_create
- 第 2 個 ref_open @84s(dwell 只 3 秒,**不 qualifying**)

**🖋 Researcher 觀察:**
P02 在 intervention 中開 ref 比較「quick glance」— baseline 全 7 個都 qualifying(dwell > 8s),intervention 4 個只 1 個 qualifying。**這也是 contamination 表現**:已經看過 ref 內容,再看只是 quick reminder,不需要 deep dwell。

### 段落 3.5 · 89s · **int_1 shown**

**介入內容(wizard audit):** 「**任務量的多寡影響工作效率,也許還可以考慮休息時間的安排如何影響工作狀態**」

性質:content-aware — wizard 看到 user 已列「任務量多寡」,提議延伸到「休息時間」。

### 段落 3.6 · 89–135s(46 秒)· **接受評估期**(比 P01 intervention 的 55.9s 短 18%)

**Log 證據:**
- 此期間 user 持續產 note
- ref_open #3 @99s(dwell 4s,不 qualifying)— quick glance

**🖋 Researcher 觀察(latency 對比):**
- P01 acceptance latency:55.9 秒
- P02 acceptance latency:**46 秒**(短 18%)

P02 比較快 accept — 對應 P02 trait「高 ambiguity tolerance」(願意快點接受不確定 input,不糾結)。

**訪談證據(Q5_prime):**
- 「**對這個也可以安排進去,讓我聯想到蕃茄時鐘**。當時看到瞬間的感覺蠻平穩的,然後讓我聯想畫面,從而加入想法。」

→ P02 看到 intervention 不是「啊!對!就是這個」(P01 那種強反應),而是「**平穩的**」+「**聯想到**」— 不同 trait 對同類 intervention 的不同 affect。

### 段落 3.7 · 135s · **E007c acceptance** ✓

**Log 證據:**
- intervention_response = accept
- FSM:HESITATION → BASELINE(auto-route)→ AMUSEMENT_SUCCESS

**訪談證據(Q8):**
- 「**部分參考**,因為我沒有寫下要安排休息時間安排,而是讓我聯想到蕃茄時鐘」

**🖋 Researcher 觀察:**
注意 **user 點了 accept button 但 self-report 是「部分參考」**。這是有意思的 nuance — 點擊 accept 跟 cognitive ownership 不一定 1:1 對應。

P01 是「採用了它的方向」(完整 own),P02 是「部分參考...聯想到我自己的版本」(轉化過再用)。**同樣是 accept,認知處理層次不同**。

### 段落 3.8 · 135–644s(~8.5 分鐘)· AMUSEMENT_SUCCESS 期 + 21 notes 累積

**Log 證據:**
- 18 個 note_create + 多 commit
- **0 個 modality switch**(對比 baseline phase 1 是 33 次!)
- 1 個 ref_open @151s(dwell 7.8s,差一點點 qualifying — 仍判 false)

**訪談證據:**
- Q1:「**前面已經做過一樣的了,所以再這邊我能更快的寫出來、窮舉出來**」 — F-03 contamination 明確
- Q9:「**立即新增...蕃茄時鐘,然後又繼續接下去做其他的發想,過程蠻順暢的**」

**🖋 Researcher 觀察(F-05 emergent):**
P02 baseline phase 1 是 「**多模態 explorer**」(33 switches × 3 modality),P02 intervention phase 1 是 「**efficient enumerator**」(0 switches, text only)。**同一個 persona 在兩個 run 中 trait 表達顯著不同**。

→ 對 paper §3.1 (designer-as-research-instrument) 跟 §5.5 limitations 都重要:**within-subject same-task 設計下,intervention run 不能單獨 read 為「P02 純粹 trait + intervention 反應」**,必須跟 baseline 對比看。

### 段落 3.9 · 644s · phase 1 → 2 邊界

---

## 四、Phase 2(644–858s, 3.6 分鐘)實際發生什麼

### 段落 4.1 · 644–657s · phase boundary + 13s 思考

### 段落 4.2 · 657–695s(38 秒)· 選 6716 + 25 秒沉默 + 2 backspace

**Log 證據:**
- 657s:select 6716
- 657–682s:**25 秒完全沒事件**(user 在 justification 區塊操作?)
- 682s:backspace -1
- 685s:backspace -1

**🖋 Researcher 觀察:**
跟 P02 baseline 段落 6.2(也是 17 秒沉默 + backspace pattern)很像,**但這次沒導致 unselect**(沒 LC-E11 bug)。

### 段落 4.3 · **695s · LC-E14 reconfirmed**

**Log 證據:**
- E001_engagement,trigger_event = "first_keystroke",**char = 'x'**
- 緊接著 fsm_transition `E002_pre_expression_dwell_exceeded`
- FSM:BASELINE → STRESS_HESITATION

**為什麼 reconfirm:**

跟 P02 baseline 1411s 完全一樣的 LC-E14 bug — FSM 「first_keystroke」邏輯只認 printable / Enter,**不認**:
- `note_select`(657s 已發生)
- `backspace_burst`(682s 跟 685s 已發生)

所以 phase 2 從 644s 開始到 695s 共 51 秒 user 已活躍,FSM 卻判定「剛剛才開始 express」,立即 false-fire E002(因為 51s > 3s threshold)。

**🖋 Manual annotation:**
- **FSM 自動:** STRESS_HESITATION(**錯誤標籤**,跟 P02 baseline 1411s 同 bug)
- **Researcher 三角驗證:** user 此時已在主動 phase 2 working,**不是 HESITATION**

### 段落 4.4 · 695–722s · 2 大 backspace(-8, -3)

**Log 證據:**
- 700s:-8 chars
- 707s:-3 chars

→ 此時 user 在 6716 的 justification 上重度修改,**FSM 仍標 HESITATION(LC-E14 後遺症)**。

### 段落 4.5 · **722s · int_2 shown**

**Log 證據:**
- FSM state at trigger:STRESS_HESITATION(wizard trigger condition correct)
- intervention event 寫入 log
- **後面 136 秒到 session end 都沒有 intervention_response 事件**

### 段落 4.6 · 722–737s · 持續寫 6716

**Log 證據:**
- 15 秒沒事件(user 在 justification 區塊寫)

### 段落 4.7 · 737–776s · commit 6716(26 字)→ select 6145 → commit 6145(21 字)

**Log 證據:**
- 737s:justify_commit 6716 len=26
- 737s:select 6145
- 744/758s:2 個 backspace
- 776s:justify_commit 6145 len=21

→ 雖然 int_2 還掛在那,user **完全像沒看到一樣**繼續做 phase 2 selection + justification。

### 段落 4.8 · 776–825s · 選 8417 + **8 次連環 backspace burst**

**Log 證據:**
- 776s:select 8417
- 780s 到 825s:8 個 backspace_burst(-2, -1, -1, -9, -1, -2, -1, -4)
- 49 秒內 8 次 burst,平均每 6.1 秒一次

**🖋 Researcher 觀察(cognitive frustration territory):**
跟 P02 baseline 段 4.7 寫 88 字 justification 用 10 burst 那次很像 — 都是 single justification 重度修改,但這次只寫 23 字。FSM 標 HESITATION(LC-E14 後遺症 + LC-E08 threshold 沒抓),**實際 user 在 cognitive frustration territory**。

**🖋 Manual annotation:**
- **FSM 自動:** STRESS_HESITATION(來自 LC-E14 後遺症)
- **Researcher 三角驗證:** **STRESS_FAILURE / STRESS_FRUSTRATION-equivalent**(cognitive 來源)

### 段落 4.9 · 825–839s · 最終 commit 8417(23 字)

### 段落 4.10 · **858s · session end — int_2 完全沒回應**

**Log 證據:**
- FSM:STRESS_HESITATION → TIMEOUT_OR_FAIL(session_end_user_declared_end)
- int_2 從 722s 觸發到 858s session end,**136 秒**期間沒有任何 intervention_response

**這是這個 batch 最重大的發現 — passive ignore**。

---

## 五、Passive ignore — 重新框架為 **P02 trait expression,非 FSM model 缺口**

> ⚠️ **2026-05-20 review 後重大解讀更正**:初版我把 int_2 passive ignore 標為 LC-E15「FSM E007 model 缺口」。User review 後 surface 出更精準解讀 — **passive ignore 是 P02 trait「把 AI 視為 augmentation 不是 scaffold」的具體 enactment**,**不是 model 漏抓 user 反應**。詳見 §十一 F-06。

### 觀察重述

int_2 觸發後 user 行為:
- **沒按 accept**(沒 intervention_response = accept)
- **沒按 modify**
- **沒按 ignore**
- **直接繼續 phase 2 selection + justification 寫作**
- 136 秒後 session 結束,user 自然結束 task(不是 timeout)

### 原本 LC-E15 假設(現已部分撤回)

我之前框架是:「**user 都應該 explicit response 之一**,passive ignore 是 E007 model 漏抓的 user 反應 → model 應該擴展到 4 分支」。

**這個假設預設 AI 介入是「user 必須處理的 stimulus」。但 P02 trait 把 AI 定位為「optional augmentation」 → 不處理是 trait-consistent 行為,不是 model 漏抓**。

### 修正後框架

**passive ignore 應該分兩種來源理解:**

| 來源 | 是 FSM 該抓的嗎? | 是 paper 該記的嗎? |
|---|---|---|
| **A. User 沒看到 / 漏看 card** | 可能應該抓(catch user attention gap) | UX limitation,寫 §3.7 |
| **B. User 看到但 trait 性把它當 optional,不處理** | **不該抓**(這是 trait expression,不是 stuck state) | **§4 trait narrative 必含,新增 AI cognitive role 維度** |

P02 int_2 是哪一種?從訪談證據傾向 B(trait expression):
- P02 baseline Q6 explicit:「**我還能繼續延伸可能性**」(沒 AI 也能持續)
- P02 intervention Q9 explicit:「**繼續接下去做其他的發想,過程蠻順暢的**」(AI 是 bonus)
- P02 intervention Q4 explicit:「**讓我回想...從而刺激我把剛剛的東西寫下來**」(刺激源是自己的記憶不是 AI)

→ **passive ignore 是 trait 的 「AI as augmentation」cognitive stance 表達**,不是 user attention 失誤。

### 對 paper §3.4 / §3.5 的影響(改寫前一版的甲/乙/丙)

之前提的甲(4 分支)/ 乙(3 分支 + limitations)/ 丙(3 分支 + LCS),現在加更好的方向丁:

**新方向丁 · 維持 E007 三分支 + paper §4 加「AI cognitive role by trait」維度**(推薦)
- E007 model 不動(維持 a/b/c 三分支 explicit response)
- §3.4 補充說明:passive ignore 不是 E007 漏分支,是 trait 對 AI 的 cognitive stance 表達(P01:scaffold;P02:augmentation)
- §3.6 LCS:LC-E15 降格,記載 walkthrough surface 出 「passive ignore as trait-consistent expression」的 emergent finding
- §4 narrative:P01 vs P02 trait 對比新增「AI cognitive role」維度
- §3.7 觀測欄位:`user_response_to_hint` 仍 capture explicit response;passive ignore 由 「no response within session」推得

→ 這方向 paper L3 主貢獻反而更強(不只 3 分支 model,還 surface 出 trait × AI role 維度),且不用重寫 §3.4。**最後 FSM 討論時再正式定案。**

### LC-E15 降格後的形式

不再叫「LC-E15」(降格,不是 logic conflict 而是 framework dimension finding),改稱:

**F-06(新 finding,非 LC)· P01/P02 對 AI 的 cognitive role 認知不同** — 詳見 §十一

---

## 六、🚨 LC-E16(新)· 訪談只 cover 第一個 intervention

### 觀察

P02 intervention 兩個介入:
- int_1 @89s(accept,有 explicit response)
- int_2 @722s(passive ignore,沒 response)

訪談 Q5_prime/Q8/Q9 **只問 int_1**:
```
Q5_prime: 「剛才系統在任務開始約 1 分 29 秒時給出的介入...」
                 ↑ 89s = int_1
```

**int_2 在訪談中完全沒被問到**。

### 原因

code 在 `harness/llm_interviewer.py` 的 `_build_placeholders` function:
```python
"intervention_ts": _format_elapsed(
    interventions[0]["timestamp_ms"] if interventions else None,
    session_start_ms,
),
```

只取 `interventions[0]` — 第一個 intervention。

### 影響

User 對 int_2 的 cognitive recall **永遠收集不到**:
- P02 對 int_2 是 actively ignore 還是 didn't see?
- 是有意識選擇不回應還是真的沒注意到 card?
- intervention text 是 user 覺得無用還是已經做過了?
- → 全部 unknown,因為訪談沒問

**LC-E16 是「passive ignore」這個發現變得「半盲」的根本原因** — 我們知道行為(沒按 button),但不知道 cognitive intent。

### 修復方向

`question_bank.json` Q5_prime/Q8/Q9 應該對每個 intervention 各問一次,而不是只用 `{intervention_ts}` 取第一個。

→ 未來 iteration item。

---

## 七、訪談對照總表

| Q | Quote | 對應 log 段落 | 重要性 |
|---|---|---|---|
| **Q1** | 「想的覺得差不多了,雖然不確定對不對,有沒有偏離遠端環境的議題,但是盡可能地把所想到的都先列出來,**因為前面已經做過一樣的了,所以再這邊我能更快的寫出來、窮舉出來**...」 | 段 3.8 整體 phase 1 | **F-03 cognitive contamination 強證**:explicit self-report 對前次經驗影響 |
| Q2 | 「因為任務量的多寡就會與遠端的時長有連動,從而影響遠端的環境佈置」 | Phase 2 第 1 挑「任務量的多寡」 | cognitive depth in selection |
| **Q4** | 「**讓我回想一下原先剛剛稍早前 45 分鐘,我寫了什麼?從而刺激我把剛剛的東西寫下來,然後繼續發想**」 | 段 3.2 ref open @50s | **F-03 contamination 在 ref open 行為上的具體 enactment** — 用 ref 回憶 baseline 內容 |
| Q6 | 「**休息過後,讓我原先的狀態比較好**」 | trait baseline 對 intervention 的影響 | 短期休息確實提升 P02 認知狀態 |
| **Q7** | 「**這一次的走查沒有出現什麼出乎意料的事情**」 | 整 run | **沒新 UX bug** — 對比 baseline 兩個 Q7 self-report bug |
| **Q5_prime** | 「**對這個也可以安排進去,讓我聯想到蕃茄時鐘**。當時看到瞬間的感覺**蠻平穩的**,然後讓我聯想畫面,從而加入想法。」 | 段 3.6 int_1 評估 | **P02 對 intervention affect = 平穩 + 聯想**(對比 P01「啊!對!就是這個」強烈反應)|
| **Q8** | 「**部分參考**,因為我沒有寫下要安排休息時間安排,而是讓我聯想到蕃茄時鐘」 | 段 3.7 accept moment | **「點 accept button 但認知是 partial」** — accept ≠ ownership 1:1 |
| **Q9** | 「**立即新增**...我沒有變動我的東西,反而是新增而已,然後又繼續接下去做其他的發想,**過程蠻順暢的**」 | 段 3.8 strategy change | E007c strategy change 確認 + smooth flow |

**訪談缺口:** int_2(722s)的 cognitive recall **完全沒收集**(LC-E16)。

---

## 八、E007c full trace · P02 版本 + 部分 success 解釋

```
89s   intervention shown
       wizard text: "任務量的多寡影響工作效率,也許還可以考慮休息時間的安排如何影響工作狀態"
       性質: content-aware(reference user 已列的「任務量多寡」,建議「休息時間」)
       FSM state at time: STRESS_HESITATION
       
[46 秒 evaluation — 比 P01 的 55.9s 快 18%]

135s  intervention_response = accept(但 Q8「部分參考」)
       FSM: HESITATION → BASELINE → AMUSEMENT_SUCCESS

135-644s  strategy change phase (8.5 分鐘)
       Q9:「立即新增...蕃茄時鐘」
       phase 1 累積 21 個 note,包含「蕃茄時鐘法」
       但 phase 2 final 3 picks: 任務量多寡、環境味道、沉浸式 — **蕃茄時鐘沒入選**
```

**E007c completion partial**:
- accept ✓(點了 button)
- strategy_changed ✓(新增 蕃茄時鐘 note)
- outcome=success(phase 2 完成)... **but** intervention-inspired item **沒入 final phase 2 picks**

對比 P01 intervention:介入建議的「噪音」**入 phase 2 final 3 picks**(完全 success)
P02 intervention:介入建議的「蕃茄時鐘」**沒入 phase 2 final 3**(部分 success)

→ 反映 trait 對 intervention 的 ownership 程度:
- **P01(聚斂):** 接受建議直接 own,進入 final selection
- **P02(發散):** 接受建議當作「多一個 candidate 加進池子」,phase 2 從更大 pool 挑

---

## 九、Phase 2 對比 — intervention vs baseline

| 指標 | P02 baseline phase 2 | P02 intervention phase 2 |
|---|---|---|
| 時長 | 255 秒 | 214 秒(短 16%)|
| select/unselect 動作 | 4 次嘗試(1 個失敗) | **3 次乾淨選定** |
| backspace burst | 19 次 | 15 次(少 21%)|
| justification 總字數 | 148 字(0+48+12+88)| **70 字**(26+21+23)|
| 單一最長 justification | 88 字 | 26 字 |
| UX bug? | ✓(LC-E11:**4860 有窗戶(LAST 創建)被 editingId guard 卡住**)| ✗ |
| 第 2 個介入觸發? | N/A(baseline 沒介入)| **✓ but passive ignore(LC-E15)** |

→ Intervention phase 2 整體**比較順暢但 justification 較短**。可能因為:
1. baseline 已寫過 justifications,intervention 直接 reuse 思路
2. 沒踩到 LC-E11(P02 intervention 沒 user 嘗試點 last-created note),decision 更順
3. 但 cognitive engagement 較淺(短 justification、quick 結束)

---

## 十、系統 vs 實際 對比

| 維度 | FSM 自動 | researcher 三角驗證 |
|---|---|---|
| 進過 STRESS_HESITATION | ✓✓(74s 真 + 695s LC-E14 false fire)| ✓(74s 真;695s 是錯誤標籤)|
| 進過 STRESS_FAILURE | ✗ | ✓(段 4.8 寫 8417 重度修改)|
| 進過 STRESS_FRUSTRATION(cognitive)| ✗ | ✓(段 4.8 累積 burst)|
| 進過 ACTIVE_OBSERVATION | ✗ | 弱 ✓(僅 1 個 qualifying ref,intervention 多是 quick glance)|
| 進過 AMUSEMENT_SUCCESS | ✓(135s E007c)| ✓ |
| **STRESS_HESITATION → TIMEOUT_OR_FAIL** | ✓(858s)| ✓(但 LC-E14 後遺症的 HESITATION 不是真 HESITATION)|
| **passive ignore observed**(int_2)| ✗(FSM 沒 vocabulary)| ✓(researcher annotation,LC-E15)|

---

## 十一、發現的 LC + Finding(P02 intervention 新加 + reconfirmed)

### LC-E14 reconfirmed · phase 2 first_keystroke 排除 selection/backspace
跟 P02 baseline 1411s 同 bug。此 run 在 695s false-fire E002 HESITATION。

### LC-E15(新)· Passive ignore — paper E007 model 必須擴展
- int_2 觸發後 user 完全沒按 button,直接繼續 task
- 現行 E007 三分支模型無法描述這種 user 反應
- **paper §3.4 應該擴展到 4 分支或定義 passive_ignore 為 E007a 變體**

### LC-E16(新)· Interviewer 只 cover 第一個 intervention
- code:`interventions[0]` only
- 結果:int_2 的 cognitive recall 永遠收集不到
- **與 LC-E15 連動 — passive ignore 的 cognitive intent 變半盲**

### F-03 cognitive contamination · 強烈 reconfirmed
- Q1 explicit「前面已經做過一樣的了...能更快寫出來、窮舉出來」
- Q4 explicit「用 ref 回憶 baseline 內容」

### F-05(新)· P02 trait 在 baseline vs intervention 表達顯著不同
| 維度 | baseline | intervention |
|---|---|---|
| modality switch | 33 次 | **0 次** |
| qualifying ref | 7 個 | **1 個** |
| Phase 1 時長 | 21 分鐘(exploration)| 10.7 分鐘(efficient enumeration) |

**這是 F-03 contamination 的 trait-level 具體表現** — same persona,different mode,因 prior exposure 而展現 efficiency 替代 exploration。

對 paper §3.1 designer-as-research-instrument 立場是 transparency 證據;對 §5.5 限制是 within-subject same-task 設計的已知 trade-off。

### F-06(新,paper-grade)· **P01 vs P02 對 AI 的 cognitive role 認知不同**

> 走查 surface 出兩個 persona 對 AI 介入的 **cognitive role 定位顯著不同傾向**,這是初版 paper §3.2 沒明說但 walkthrough 確認的維度。**從現有單組 walkthrough 證據觀察,需未來實證進一步確認**。

| 維度 | **P01(聚斂 + 低模糊容忍)** | **P02(發散 + 高模糊容忍)** |
|---|---|---|
| **AI 角色定位** | **Scaffold**(視為必需的救援工具) | **Augmentation**(視為可選的擴充工具) |
| **沒 AI 時的反應** | **焦慮的可能性較大、想結束** | **自己繼續延伸可能性** |
| **Direct quote** | P01 Q1:「腦袋一片空白,**在等著 AI 是否會介入來輔助**」;Q7:「**我想等 AI 介入...遲遲等不到,想馬上按下一步了跟結束**」 | P02 baseline Q6:「**我還能繼續延伸可能性**」;P02 intervention Q4:「**讓我回想...從而刺激**」;Q9:「**繼續接下去做其他的發想,過程蠻順暢的**」 |
| 收到 AI 介入時 affect | 「**啊!對!就是這個**」(強反應)| 「**蠻平穩的**,聯想到蕃茄時鐘」(平穩反應)|
| 接受後 cognitive ownership | 「**採用了它的方向**」(完整 own,直接 follow)| 「**部分參考**...聯想到我自己的版本」(轉化過再用)|
| 對 final selection 的影響 | 介入建議「噪音」**入 phase 2 final 3 picks**(完全 success) | 介入建議「蕃茄時鐘」**沒入 phase 2 final 3**(部分 success — 加進池子但 phase 2 從更大池子挑)|
| Passive ignore 機率 | 較低(會主動處理)| 較高(視為 optional,可不處理)|
| **對 UX 失敗的 affect 強度** | **較高** — P01 intervention Q4「**發慌**」+「**干擾到我不知道要寫什麼**」(LC-E02 圖像 render 失敗時)| **較低** — P02 baseline Q7「**算是介面反應問題居多**」(LC-E03 + LC-E11 雙 bug 時的冷靜列舉)|
| **遇 UX 失敗的 recovery 行為**(log 觀察)| 較長 indecision + 影響後續修改頻率(P01 baseline 椅子事件後 24s indecision + phase 2 多 backspace)| **乾淨切換到 alternative,後續無減速**(P02 baseline 窗戶 click 失敗後 17s 就接 7244,clear bug 後 phase 1 仍持續多 modality switch ~17 分鐘)|

### 為什麼 F-06 是 paper-grade finding

1. **直接強化 §3.2 兩極端 trait 設計** — 不只「發散 vs 聚斂」,**AI cognitive stance 也是兩極端傾向**
2. **重新框架原版 LC-E15** — passive ignore 從「FSM model 缺口」變「P02 trait 的 cognitive stance 表達」
3. **§4 narrative 多兩個維度** — paper §4 trait 對比章節能加「AI cognitive role」+「對 UX 失敗 affect 強度」兩個維度
4. **L3 主貢獻反而變強** — 不只 E007 三分支 model,**還 surface 出 trait × AI role × E007 path 三維交互**
5. **UX bug 跨 trait 反應對比** — LC-E02 + LC-E03 + LC-E11 不只是「imperfection retained」,還是 **trait 對工具失敗 reaction 強度的 emergent probe**(scaffold-dependent 更敏感 / augmentation-tolerant 更冷靜)

### F-06 對 paper L3 主貢獻的擴展邏輯

| Persona | trait 對 AI role | 預期最常走的 E007 path |
|---|---|---|
| P01(scaffold-dependent)| 主動處理介入(accept / ignore button)| E007a/b/c **explicit response 居多** |
| P02(augmentation-tolerant)| 視 trait 決定是否處理 | E007c **partial accept** + **passive ignore-equivalent** 居多 |

→ Paper §3.5 走查覆蓋從「P01+P02 互補 14 transitions」**改成更細的描述**:
- P01 提供 E007 explicit response side 的 raw 觀察(c branch confirmed,a/b 因架構限制未走)
- P02 提供 E007 passive 維度 + partial accept 的 raw 觀察(c-partial confirmed,passive ignore observed)
- 兩個 persona 加總 cover model 的 **「explicit + passive」雙維度**,雖然 strict 5 條 STRESS_REJECTION transitions 沒走過,**但 model 概念覆蓋達成**

### LC-E08 / LC-E09 / LC-E10 / LC-E11 / LC-E_AFFECT_TAXONOMY_GAP
跟 P01 + P02 baseline review file 共用 — 詳見對應 file 章節

---

## 十二、對 paper 的意義

- **§3.2 P02 trait 跨 run 對比:** F-05 是「same persona, different mode」的具體證據,paper §4 行為敘事必含
- **§3.2 trait 設計強化:** **F-06 加「AI cognitive role」維度** — P01 scaffold-dependent / P02 augmentation-tolerant,paper §3.2 兩極端 trait 設計新增第三個對比維度
- **§3.4 E007 model 推薦方向丁:** **維持 3 分支 + paper §4 加「AI cognitive role」維度**(不擴展到 4 分支)— passive ignore 解釋為 P02 trait expression 而非 model 缺口
- **§3.5 FSM 設計反思:** LC-E14 + LC-E16 是 FSM trigger / 訪談 protocol 的 gap;F-06 反而是 model **概念覆蓋達成**的證據(雖然 strict 5 條 transitions 沒走)
- **§3.6 LCS emergent:** 加 LC-E14 reconfirmed / LC-E16(訪談缺口)/ F-03 強 / F-05 新 / **F-06 新(paper-grade)**;LC-E15 降格為 F-06 的衍生發現
- **§3.7 觀測欄位:** 不需擴展 `user_response_to_hint` 欄位(維持 active response 三種),passive ignore 由 「no response within session」推得
- **§4 行為敘事:** 主軸三條:
  - P02 E007c partial success + P02 對 int_2 passive ignore(§4.5)
  - F-06 AI cognitive role 雙極端(§4.2 trait 對比新章節)
  - F-05 within-subject same-task contamination 具體 trait-level 表達(§4.6 或 §5.5)
- **§5.5 limitations:** F-03 contamination explicit verified + LC-E16 訪談缺口 + paper §3.5 strict 5 條 STRESS_REJECTION transitions 未走過(但 §3.4 model 概念覆蓋達成,放最後 FSM 討論定案)

---

## 十三、Imperfection-as-method 延伸

P02 intervention 保留三類 imperfection 為 method(同 P01 系列立場):

### 13.1 LC-E14(FSM phase 2 first_keystroke 排除 selection/backspace)
不是 user 看得到的 bug,但 surface paper §3.5 FSM 設計反思 — phase 2 task semantic 跟 phase 1 不同,FSM 不能用同樣 trigger logic

### 13.2 F-06(passive ignore 重新解讀)
最重大的 emergent finding(原版 LC-E15 升格 + 重新框架)。**從現有單組 walkthrough 證據觀察,需未來實證進一步確認**。**Walkthrough 沒這個 run,paper §3.2 trait 設計可能就以「發散/聚斂 + 模糊容忍度」兩維發表,reviewer 之後實證階段才發現 AI cognitive role 是第三維度傾向** — Walkthrough 在 plausibility 階段就 catch 到這個維度,**符合 RtD「設計時段 surface 問題」價值定位**。重要的是這 surface 出來的不是 E007 model 缺口(那會打折 L3 主貢獻),而是 trait 設計**可考慮**擴展(L3 主貢獻反而**變強**)。

附帶:F-06 進一步透過 LC-E02 + LC-E03 + LC-E11 三個 UX bug 的 trait 反應對比強化 — P01 scaffold-dependent trait 對 UX 失敗 affect 較強(「發慌」/「干擾」),P02 augmentation-tolerant trait 對 UX 失敗 affect 較弱(「介面反應問題居多」),log 行為也對應(P01 indecision 延續較久,P02 乾淨切換到 alternative)。

### 13.3 LC-E16(訪談只 cover 第一個 intervention)
看似小 bug,但跟 LC-E15 連動讓 passive ignore 的 cognitive intent 變半盲 — 是 protocol design 層的盲點,paper §3.7 訪談章節必補

### 13.4 RtD 立場一句話

> 此 run 的方法論價值不在「P02 完美 E007c trace」,而在「E007 model 在 walkthrough 階段被 catch 到不完整」。**Walkthrough 的設計目的就是讓 model 的盲點 surface,passive ignore 這種 emergent variant 是 RtD 範式「設計時段 plausibility 驗證」的最強單一 case**。
