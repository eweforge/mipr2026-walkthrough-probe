# Reference Images (Walkthrough Stimulus Material)

[English](README.md)

走查中「參考資料」面板顯示的 6 張遠端工作場景照片，為論文 §III 任務情境的一部分。
操作者開啟這些圖片的行為即 E005 (active observation) 的觸發來源，
記錄於 `runs/*/walkthrough_log.jsonl` 的 `reference_open` 事件。

## 場景配置

6 張圖涵蓋不同的空間配置、採光條件與人因設計程度：

| 檔名 | 場景 |
|---|---|
| `wfh-1.png` | 自然光窗景旁的個人工作桌 |
| `wfh-2.png` | 共用客廳／開放式工作區 |
| `wfh-3.png` | 較封閉的小型書房空間 |
| `wfh-4.png` | 多螢幕配置的人因設計工作站 |
| `wfh-5.png` | 加入植物／個人物件的工作空間 |
| `wfh-6.png` | 共用桌面／餐桌型工作場景 |

規格：寬高比約 10:7（CSS 以 `cover` 處理，實際尺寸不需一致）。
若檔案不存在，UI 會 fallback 顯示「圖像尚未提供」的虛線框，不會 404。

## 來源與授權

圖片於 2026-05-19 選定，來源如下：

| 檔名 | 攝影者 | 平台 | 授權 |
|---|---|---|---|
| `wfh-1.png` | Taryn Elliott | Pexels | Pexels License |
| `wfh-2.png` | （未記錄） | Pexels | Pexels License |
| `wfh-3.png` | Igor Omilaev | Unsplash | Unsplash License |
| `wfh-4.png` | （未記錄） | Pexels | Pexels License |
| `wfh-5.png` | （未記錄） | Pexels | Pexels License |
| `wfh-6.png` | （未記錄） | Pexels | Pexels License |

**授權說明**：Pexels License 與 Unsplash License 均允許免費下載、使用、修改與
再散布，涵蓋商業用途，且不以姓名標示為必要條件。本打包重新散布這些圖片
符合原授權條款。

**記錄完整性**：`wfh-2 / 4 / 5 / 6` 的個別攝影者姓名於選圖當時未逐張記錄，
僅記錄平台與授權別。上述兩種授權不要求姓名標示，故不影響散布合法性，
但姓名標示的記錄確為不完整 — 在此據實載明，不宣稱為完整的出處清單。
