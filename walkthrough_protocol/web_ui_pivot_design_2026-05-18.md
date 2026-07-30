---
title: Web UI Pivot - Editorial / Academic Journal Aesthetic
date: 2026-05-18
status: 方向鎖定(2026-05-18 03:48),準備實作
supersedes: harness/task_interface.py(tkinter UI 將被取代)
linked:
  - walkthrough_protocol_design_2026-05-18.md
  - harness_implementation_plan_2026-05-19.md
---

# Web UI Pivot Design

## V0:為何 pivot 出 tkinter

| 維度 | tkinter | HTML / Web |
|---|---|---|
| 開發速度 | 快(stdlib + 同個 Python process) | 慢(需 web server + JS + WebSocket) |
| 視覺品質 | 80 年代質感,macOS 原生不友善 | 現代化、可給 paper 截圖 |
| 中文渲染 | 看 macOS font 臉色,且 system default fg/bg 衝突 | CSS / Google Fonts 可完整控制 |
| Sketch/Diagram | 砍掉只剩 declare 按鈕(假動作) | HTML canvas 可真畫,future-proof |
| Keystroke 計時 | trivial(直接 binding) | WebSocket round-trip,但 timing 精度可接受 |
| HCI paper 適配 | 弱 | 強(reviewer 看 paper 截圖會感覺「設計過」)|
| Reproducibility 影響 | 無 | 無(僅前端,後端 modules 不動) |

**Trigger 點(2026-05-18 03:33)**:第一次 smoke test 時 UI 視覺問題(側邊面板文字看不見、配色衝突、90 年代 raw 質感)讓 user 直接吐槽「這個視覺風格⋯⋯」。決定凌晨即時 pivot。

## V1:Aesthetic 方向 — Editorial / Academic Journal

選 editorial / academic 而非 maximalist / playful / brutalist 的理由:

1. **論文 reviewer 看 paper 截圖會感覺「設計過」** — editorial 質感跟 academic publication 視覺語言對齊
2. **走查 60 分鐘 sustained focus** — 不能 maximalist chaos / 鮮豔配色,user 會 30 min 就累
3. **繁體中文 readability** — 宋體 display + 黑體 body 是中文 publication 經典範式
4. **凌晨開發 + 長時間使用** — warm off-white background 不亮瞎眼,paper-like feel
5. **介入提示需「該抓注意力時抓得到」** — 底色 calm + 介入時用 high-contrast accent(琥珀金)= 對比鮮明,user 不會 miss 也不會疲勞

## V2:Aesthetic 鎖定

### V2-1:配色

```
背景     #f8f5f0   暖紙白(off-white,paper-like)
深文字   #1a1a1a   墨黑(主要 body)
次文字   #6b6359   暖灰(metadata / labels)
強調     #722f37   深酒紅 / 暗酒紅(banner + accent)
hairline #d8d2c8   細邊(subtle dividers)
介入提示 #c89b3f   琥珀金(warm,attention-grabbing 不刺眼)
```

設計原則:dominant + sharp accent,不要 timid evenly-distributed palette。

### V2-2:字體

```
Display    Source Han Serif TC(思源宋體 繁中)+ EB Garamond(英)
Body       Source Han Sans TC(思源黑體 繁中)+ Source Sans 3(英)
Monospace  JetBrains Mono(timestamps / persona ID / state tags)
```

明確避免:Inter / Roboto / Arial / system-ui(generic AI aesthetics)。

### V2-3:Layout

```
┌──────────────────────────────────────────────────────────────────────┐
│  RESEARCH STUDY · SC02-EC                       2026-05-18  03:42 AM │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  P01  ·  INTERVENTION  ·  PHASE 1                                    │
│  ────────────                                                        │
│                                                                      │
├──────────────────────────────────────────────────┬───────────────────┤
│                                                  │                   │
│  對遠端工作者而言,最重要的環境訊號是什麼?       │  STATE             │
│  Phase 1(發散):列舉環境訊號,不設下限           │  BASELINE         │
│                                                  │                   │
│  ┌────────────────────────────────────────────┐ │  MODALITY          │
│  │  [text editor area, warm bg,              │ │  ◉ text           │
│  │   refined typography, generous padding]   │ │  ○ sketch         │
│  │                                            │ │  ○ diagram        │
│  │                                            │ │                   │
│  │                                            │ │  REFERENCE         │
│  │                                            │ │  + text_doc       │
│  │                                            │ │  + image          │
│  │                                            │ │  + video          │
│  │                                            │ │                   │
│  └────────────────────────────────────────────┘ │  → enter phase 2  │
│                                                  │  → end run         │
└──────────────────────────────────────────────────┴───────────────────┘
   3 events  ·  0 interventions  ·  modality: text
```

**介入提示(從頂部滑入)**:
```
┌──────────────────────────────────────────────────────────────────────┐
│  ⏵  也許環境訊號不是 visible 的,而是 ambient 的            ✕      │
└──────────────────────────────────────────────────────────────────────┘
```

設計原則:
- 不對稱、不對齊 grid 的元素(staggered reveal on load)
- 細 hairline divider 取代 box border
- inline 文字按鈕(`→ enter phase 2`)取代 boxy buttons,跟 editorial 文字流一致
- 介入提示用宋體 italic + 從頂部滑入的 motion(襯托 academic 質感的「marginalia」感)

## V3:Differentiator(讓人記得的「一個點」)

**介入提示用宋體 italic + 琥珀金 band + 從頂部滑入的 motion**。其他 academic walkthrough harness 都長一樣(普通 div + 普通 alert),這個介入瞬間像「期刊的 marginalia」突然冒出來。

## V4:Tech stack(2026-05-18 04:00 update,升級到 React)

- **FastAPI**(後端):輕量、async、WebSocket built-in
- **WebSocket**:keystroke 即時傳、介入即時推
- **Vite + React 18 + TypeScript**(前端):component model 適合 editorial layout;品質優先
- **Motion**(framer-motion fork):intervention 滑入動畫 + 細微 transition,frontend-design skill 推薦
- **Google Fonts CDN**:Source Han Serif TC + EB Garamond + Source Sans 3 + JetBrains Mono
- **整合既有 modules**:FSMObserver / EventCapture / LLMWizard / LLMInterviewer 不動,只重寫 UI 層
- **Build flow**:`npm run build` → dist/ → FastAPI serve static,單一 `python run_walkthrough_web.py` 啟動

### V4-1:檔案結構

```
walkthrough_protocol/
├── harness/web/                       後端
│   ├── server.py                      FastAPI app + WebSocket endpoints
│   └── walkthrough_session.py         session 狀態管理(包後端 modules)
├── frontend/                          前端 (Vite + React + TS)
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── index.html
│   └── src/
│       ├── main.tsx                   React entry
│       ├── App.tsx                    主 component
│       ├── components/
│       │   ├── Banner.tsx             ACTIVE PERSONA banner
│       │   ├── TaskEditor.tsx         主編輯區
│       │   ├── SidePanel.tsx          側邊宣告面板
│       │   ├── Intervention.tsx       介入提示 overlay(Motion)
│       │   ├── StatusBar.tsx          底部 status
│       │   └── InterviewView.tsx      訪談視圖(switch view)
│       ├── lib/
│       │   ├── websocket.ts           WS client
│       │   └── types.ts               TS types
│       └── styles/
│           └── global.css             editorial 配色 + 字體
└── frontend/dist/                     build 輸出,FastAPI serve from here
```

### V4-2:WebSocket protocol

Client → Server:
```json
{"type": "keystroke", "char": "網", "timestamp_ms": 1716250125345}
{"type": "modality_switch", "to": "sketch", "timestamp_ms": ...}
{"type": "reference_open", "ref_type": "text_doc", "timestamp_ms": ...}
{"type": "phase_transition", "to_phase": 2, "timestamp_ms": ...}
{"type": "end_run"}
```

Server → Client:
```json
{"type": "fsm_state", "state": "STRESS_HESITATION"}
{"type": "intervention", "id": "int_1", "text": "也許環境訊號不是 visible 的...", "modality": "text"}
{"type": "interview_start"}  // task end → 切到 interview 視窗
```

### V4-3:Entry point

```
walkthrough_protocol/run_walkthrough_web.py <run_id> <persona> <condition>

→ 啟動 FastAPI server on http://localhost:8765
→ 自動開瀏覽器到 http://localhost:8765
→ user 在瀏覽器做 task
→ 結束 run → 自動切到 /interview 頁面
→ 全部完成 → server 關閉,exit
```

## V5:Implementation 階段(estimated 2-3 hr)

```
Step 1 (~15 min)  加 dependencies (fastapi / uvicorn / python-multipart) + 建目錄
Step 2 (~45 min)  walkthrough_session.py — 包既有 modules,提供 process_event + get_state APIs
Step 3 (~45 min)  server.py — FastAPI + WebSocket endpoints + 自動開瀏覽器
Step 4 (~45 min)  static/index.html + style.css + app.js — editorial 介面
Step 5 (~15 min)  interview.html(獨立頁面,跑 LLMInterviewer)
Step 6 (~20 min)  smoke test + bug fix
```

執行優先:Step 2 與 Step 4 平行可能(後端 API + 前端 UI 解耦)。Step 5 訪談可暫用 console 模式 fallback(現有 main.py 的訪談邏輯沿用),先確保走查主流程通。

## V6:預期 trade-off

- ✅ 視覺品質大幅提升,paper 截圖可用
- ✅ 中文渲染可控,跨字體 fallback 明確
- ✅ 介入提示有「marginalia 質感」differentiator
- ⚠️ 多一層 web stack,增加 deps + 啟動步驟
- ⚠️ Sketch / diagram modality 仍只 declare(canvas 真畫圖留 future,跟 tkinter 版一致)
- ⚠️ 凌晨開發,品質要 post-hoc review(明天精神好時看一次)

## V7:鎖定狀態

| 項目 | 狀態 |
|---|---|
| Aesthetic direction(editorial / academic journal) | ✅ 鎖定 |
| 配色 | ✅ 鎖定 |
| 字體 | ✅ 鎖定 |
| Layout 結構 | ✅ 鎖定(細節實作時可微調間距) |
| Tech stack(FastAPI + vanilla JS) | ✅ 鎖定 |
| 走查主流程 | 開工後可能微調 |
| 訪談 UI(獨立頁面 vs console fallback) | 開工後決定 |

---

## 連結

- 主 design doc:`walkthrough_protocol_design_2026-05-18.md`
- 原 tkinter implementation plan:`harness_implementation_plan_2026-05-19.md`
- 既有後端 modules(不動):`harness/{logger,event_capture,fsm_observer,llm_wizard,llm_interviewer}.py`
- 將被取代:`harness/task_interface.py`(保留但 deprecated)
