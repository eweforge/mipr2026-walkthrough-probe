# MIPR 2026 — Reproducibility Package

**Paper**: Surfacing Stress Subtypes through Cognitive-Variation-Conditioned Agentic LLM
Co-Ideation: A Walkthrough Probe of Behavioral Trajectories
**Authors**: Siao-Rou Jheng, Ya-Chen Chang, Teng-Wen Chang (NYUST)
**DOI**: [10.1109/MIPR70517.2026.00073](https://doi.org/10.1109/MIPR70517.2026.00073)

[English version](README.md)

---

## 這份打包是什麼

論文 §III 描述的 Phase 1 走查工具（instrument）本身，連同 §IV 觀察 O-01~O-07 所依據的
原始行為日誌，以及可獨立執行的驗證腳本。

範圍限定於**工具與資料**：論文全文、LaTeX 原始碼與圖檔不隨附，
請由論文正式發表管道取得。下方「論文元素 → 程式碼對照」提供兩者的對應關係。

**程式碼版本固定在論文投稿時的快照**（開發版本控制系統的 `e3567ed`，2026-05-21）。
該快照之後的開發已為 Phase 2 部署改動若干參數，與論文 Table II 不符 —
完整差異揭露於 `CHANGES_SINCE_PAPER.md`。

本打包為**自足**物件：不含版本控制歷史，也不需要存取任何線上程式碼倉庫即可完整驗證。

---

## 執行環境

Phase 1 四場走查全在單一台本機執行完畢。本快照不含任何託管部署 —— 沒有容器映像、
沒有雲端服務、沒有資料庫。這是 Phase 1 設計本身的性質，而非缺漏：四場走查由研究者
當場扮演 persona 執行，所有資料寫入本機檔案系統。

| 層 | 實作 |
|---|---|
| FSM observer、事件擷取、日誌 | Python 3.10+，標準函式庫加 PyYAML |
| 後端 | FastAPI + uvicorn，以 WebSocket 與瀏覽器通訊，綁定 localhost |
| 前端 | React 18 + TypeScript，以 Vite 建置；轉場用 framer-motion |
| LLM（Wizard 與 Interviewer） | 本機 Ollama，模型 `qwen2.5:14b-instruct-q4_K_M` |
| 輸出後處理 | `opencc-python-reimplemented`（s2twp，台灣用語轉換） |
| 按鍵擷取 | `pynput` |
| 儲存 | 本機檔案系統 —— `runs/` 下的 CSV 與 JSONL |

託管部署（容器映像、代管 Postgres、遠端受試者場次）屬 Phase 2，在此刻意不納入，
見 [CHANGES_SINCE_PAPER.zh-TW.md](CHANGES_SINCE_PAPER.zh-TW.md)。

---

## 如何驗證

需 Python 3.10+：

```bash
cd walkthrough_protocol
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

兩支驗證腳本皆不需 LLM 端點、不需網路，直接讀取隨附日誌重算論文數字。

### 1. RQ2 三標準驗證

```bash
python verify_rq2.py     # → runs/rq2_verification_aggregate.md
```

產出報告已附在 `runs/rq2_verification_aggregate.md`。

> **重要：此腳本輸出的覆蓋率低於論文 Fig 2，兩者並不矛盾。**
> `verify_rq2.py` 只計算 **FSM strict 自動觸發**、且**逐 persona 分別**計算
> （由「缺少」清單推得：P01 canonical 覆蓋 6/14、P02 4/14）。論文 Fig 2 的「2 條未觀察」是
> **strict 6/14 + researcher-annotated 6/14 = 12/14 documented**、P01+P02 合併後的結果。
> 兩種判讀的完整逐條對照見 `runs/_pdf_source.md` §7.3 與 §8.2；
> 標註依據（log 行為 signature × 訪談 cognitive recall 三角驗證）見
> `runs/p01_review/`、`runs/p02_review/`。
> 真正未觀察到的 2 條為 #7 FRUSTRATION→REJECTION 與 #10 REJECTION→FAILURE (E007b)，
> 與論文 §IV-A 一致。

**腳本輸出可與論文交叉核對**：本腳本算出的
**合併 strict 覆蓋 = 6/14，條目為 #1, #2, #4, #5, #13, #14**，
與 `runs/_pdf_source.md` §8.2 人工 cell-level 判讀的「strict 走過 6/14
（#1, #2, #4, #5, #13, #14）」**逐條相同**。
即論文的 strict 基數可由本腳本獨立重算驗證；其上再加 annotated 6/14 得 12/14 documented。

> **與 `e3567ed` 的唯一程式碼差異**：`verify_rq2.py` 已修正並整理輸出。
> 投稿當時版本的覆蓋率分子誤用 `len(per_persona_transitions[persona])`，
> 把終結轉移 `→ TIMEOUT_OR_FAIL` 也算進 14 條 canonical 的分子（P01 印成 8/14）。
> 現版本改以 canonical 交集計算，並加上 #N 編號、合併覆蓋、非 canonical 轉移分列、
> 以及量測範圍說明。**此修正只影響報表呈現，不改變任何 Pass/Fail 判定
> （判定一向使用 `missing` 集合），也不改變論文任何數字。**
> 其餘檔案與 `e3567ed` 逐檔相同。

### 2. LCS audit（缺失轉移歸因）

```bash
python audit_missing_transitions.py
```

對每條未觸發的轉移區分「行為到了但 FSM 沒抓」與「行為真的沒到」，
即論文 §III 所述 LCS 的自動化部分。

### 3. 走查 web UI

```bash
cd frontend && npm install && npm run dev     # 前端
python run_walkthrough_web.py                 # 後端（另開終端）
```

需自備 LLM 端點；本快照使用本機 Ollama + `qwen2.5:14b-instruct-q4_K_M`。

---

## 論文元素 → 程式碼對照

| 論文位置 | 對應檔案 |
|---|---|
| Fig 1 System architecture | `harness/main.py`、`harness/web/server.py`、`harness/web/walkthrough_session.py` |
| Fig 2 八狀態十四轉移 FSM | `harness/fsm_observer.py`（`FSMState` 列舉 L23-31；`CANONICAL_TRANSITIONS` L37-52） |
| Table I Persona 建構規則 | `walkthrough_protocol_design_2026-05-18.md` |
| **Table II A. LLM Reproducibility Lock** | `harness/config/reproducibility_lock.yaml` |
| **Table II B. 8 Puzzle Variables** | `harness/config/puzzle_vars_default.yaml` L4-13 |
| **Table II C. Wizard Rate-Limiting** | `harness/config/puzzle_vars_default.yaml` L16-17 |
| **Table II D. Additional Thresholds** | `harness/config/puzzle_vars_default.yaml` L32-47 |
| Table III 事件分類 E001–E007 | `harness/event_capture.py`、`harness/fsm_observer.py` |
| §III Wizard / Interviewer / Recorder 角色 | `harness/llm_wizard.py`、`harness/llm_interviewer.py`、`harness/logger.py` |
| §III 雙格式日誌（CSV + JSONL） | `harness/logger.py` |
| §III LCS（Logic Correction Sheet） | `runs/_pdf_source.md`、`audit_missing_transitions.py` |
| §IV O-01~O-07 證據 | `runs/run_P0{1,2}_{baseline,intervention}_2026-05-19/` |
| §IV 研究者標註（三角驗證之一） | `runs/p01_review/`、`runs/p02_review/` |
| Fig 3 走查軌跡 | 資料來源為 `runs/*/walkthrough_log.jsonl` 的事件時間戳；圖本身以 drawio 手繪，無產圖腳本，故不隨附 |

### Table II 逐項核對結果

打包時已逐格比對論文 Table II 與 `harness/config/`：**全部相符，無差異**。

涵蓋 model（`qwen2.5:14b-instruct`）、temperature（0）、seed（42）、
top_p / top_k / num_predict（1.0 / 1 / 150）、post_processing（opencc）、
prompt_version（v1.0）、8 個 puzzle variables、Wizard rate-limiting、
以及 D 區四項 additional thresholds。

---

## 目錄結構

```
├── README.md                          英文版
├── README.zh-TW.md                    ← 本檔
├── CHANGES_SINCE_PAPER.md             投稿後這份程式碼還改了什麼
├── CHANGES_SINCE_PAPER.zh-TW.md       同上，繁體中文
├── CITATION.cff                       引用格式（GitHub「Cite this repository」）
└── walkthrough_protocol/              走查工具與資料（相對路徑保持原狀，可直接執行）
    ├── harness/                       核心 instrument
    │   ├── fsm_observer.py            八狀態 FSM（論文 Fig 2）
    │   ├── event_capture.py           事件擷取（E001–E007）
    │   ├── llm_wizard.py              Wizard 介入生成
    │   ├── llm_interviewer.py         走查後訪談
    │   ├── logger.py                  雙格式日誌（CSV + JSONL）
    │   ├── task_interface.py          任務介面
    │   ├── web/                       WebSocket server + session 管理
    │   └── config/                    論文 Table II 的全部參數
    ├── frontend/                      走查 web UI（React + TypeScript）
    ├── runs/                          4 場走查的原始日誌 + 研究者標註審閱
    ├── verify_rq2.py                  RQ2 三標準驗證腳本
    ├── audit_missing_transitions.py   LCS audit 腳本
    └── *.md                           走查協定與實作設計文件
```

---

## 資料說明

`runs/` 下四個資料夾為論文 §IV 的完整證據基礎：

| Run | walkthrough_log | 內容 |
|---|---|---|
| `run_P01_baseline_2026-05-19` | CSV + JSONL | P01 基線（456 s，Fig 3 上排） |
| `run_P01_intervention_2026-05-19` | CSV + JSONL + wizard audit | P01 介入條件 |
| `run_P02_baseline_2026-05-19` | CSV + JSONL | P02 基線（21 min / 40 commits） |
| `run_P02_intervention_2026-05-19` | CSV + JSONL + wizard audit | P02 介入條件（858 s，Fig 3 下排） |

每個 run 另含 `llm_interviewer_audit.jsonl`（訪談逐題 LLM 呼叫稽核）。

未包含的資料及其理由，見下節「倫理、去識別與資料保護」。

---

## 倫理、去識別與資料保護

### 走查性質

四場走查均由研究者本人分飾 P01/P02 兩個 persona 執行（論文 §III、§V-A 已載明
N=2、single-designer enactment 之限制）。因此 `runs/` 內的行為日誌與訪談回答，
其資料主體即為論文列名作者本人，不涉及第三方受試者。
資料蒐集依機構審查程序辦理，取得知情同意並經假名化。

### 為何以打包形式釋出，而非開放程式碼倉庫

本研究的開發版本控制歷史中，修訂訊息與差異內容含有 Phase 2 受試者的可識別資訊。
版本控制歷史一經散布即無法可靠回收（既有的本機複本不受後續歷史重寫影響），
因此**開發倉庫維持非公開**，改以本打包作為對外釋出的物件 —
打包只包含檔案的最終內容，不含任何修訂歷史。

### 去識別稽核

打包完成後，已對打包內全部檔案執行下列檢查，結果均為未發現：

| 檢查項 | 結果 |
|---|---|
| 版本控制目錄／設定檔（`.git*`） | 無 |
| 憑證檔（`.env`、`*.key`、`*.pem`） | 無 |
| 金鑰字串樣式（`gsk_*`、`sk-*`、Supabase key） | 無 |
| Phase 2 受試者姓名 | 無 |
| Phase 2 受試者代碼（六碼） | 無 |
| 電子郵件位址 | 無（僅工具產生的 `noreply@` 佔位） |
| 稱謂式個人指稱（指導教授、同儕等） | 無 |
| 訪談回答全文（27 筆）逐筆檢視 | 均為研究者本人作答，未提及他人姓名 |

唯一出現的姓名為論文列名作者本人的帳號識別（見 `reproducibility_lock.yaml`
的 `locked_by` 欄位等處），屬版本鎖定的稽核軌跡，予以保留。

### 未包含的資料

- **螢幕錄影**（四場走查共約 900 MB）：含可辨識畫面，留存於研究者本機。
  論文 O-01~O-07 的行為判定均可由 `runs/` 的 CSV／JSONL 獨立驗算，不依賴錄影。
- **Phase 2 真實受試者資料**：不屬本篇 Phase 1 的證據基礎，且涉及受試者隱私。

---

## 授權與引用

程式碼與資料供論文審查與學術重製使用。引用請用論文正式書目資訊：

> Jheng, S.-R., Chang, Y.-C., & Chang, T.-W. (2026). Surfacing stress subtypes through cognitive-variation-conditioned agentic LLM co-ideation: A walkthrough probe of behavioral trajectories. In *2026 IEEE International Conference on Multimedia Information Processing and Retrieval (MIPR)*. IEEE. https://doi.org/10.1109/MIPR70517.2026.00073

GitHub 頁面右側的 **Cite this repository** 按鈕（來自 `CITATION.cff`）可直接複製 APA 與 BibTeX 格式。

### 第三方素材

`walkthrough_protocol/frontend/public/ref-images/` 的 6 張走查刺激圖片
（遠端工作場景照）取自 Pexels 與 Unsplash，依 Pexels License 與 Unsplash License
使用。兩者均允許再散布且不強制姓名標示。逐張來源與授權見該目錄的 `README.md`。
