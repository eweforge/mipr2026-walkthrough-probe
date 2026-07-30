import { AnimatePresence, motion } from "framer-motion";
import type { RunConfig } from "../lib/types";
import { getTaskPrompt } from "../lib/taskPrompts";

interface Props {
  config: RunConfig | null;
  visible: boolean;
  onDismiss: () => void;
}

export function OnboardingModal({ config, visible, onDismiss }: Props) {
  const persona = config?.persona ?? "P01";
  const condition = config?.condition ?? "baseline";
  const prompt = getTaskPrompt(config?.test_mode);
  const isTest = !!config?.test_mode;

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          className="onboarding-backdrop"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.25 }}
        >
          <motion.section
            className="onboarding-panel"
            initial={{ y: 24, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: 8, opacity: 0 }}
            transition={{ type: "spring", stiffness: 240, damping: 28 }}
          >
            <header className="onboarding-header">
              <div className="onboarding-eyebrow">
                {isTest ? "⚠ 測試環境(非正式走查)" : "◆ 研究情境"}
              </div>
              <h1>
                <span className="study-code">{prompt.scenarioCode}</span>
              </h1>
              <div className="onboarding-meta">
                <span className="persona-tag">{persona}</span>
                <span className="sep">·</span>
                <span className="condition-tag">{condition}</span>
              </div>
            </header>

            <div className="onboarding-body">
              <p className="onboarding-lede">
                {isTest
                  ? "這是測試環境,題目是為驗證系統用,跟正式走查無關。"
                  : "你即將進行一個思考任務。請放鬆專注,自然完成。"}
              </p>

              <div className="onboarding-section">
                <div className="section-label">任務</div>
                <p className="section-text">{prompt.question}</p>
              </div>

              <div className="onboarding-section">
                <div className="section-label">第一階段(發散)</div>
                <p className="section-text">
                  {isTest
                    ? "列舉午餐選項,不設下限。隨意寫即可,目的是驗證系統流程。"
                    : "列舉環境訊號,不設下限。想到什麼寫什麼 / 畫什麼,不需要篩選或排序。"}
                </p>
              </div>

              <div className="onboarding-section">
                <div className="section-label">操作</div>
                <ul className="onboarding-list">
                  <li>
                    <span className="bullet">·</span>
                    三種表達模態任意切換:<em>文字</em> / <em>草圖</em> / <em>圖表</em>
                  </li>
                  <li>
                    <span className="bullet">·</span>
                    草圖、圖表可拖曳 + 滾輪縮放(像 Miro / FigJam)
                  </li>
                  <li>
                    <span className="bullet">·</span>
                    右側可隨時開啟 reference(文獻摘要 / 圖像參考)
                  </li>
                  <li>
                    <span className="bullet">·</span>
                    列得差不多了,按右下 <code>→ enter phase II</code> 進入下一階段
                  </li>
                  <li>
                    <span className="bullet">·</span>
                    隨時可按 <code>→ end run</code> 結束
                  </li>
                </ul>
              </div>

              <div className="onboarding-section">
                <div className="section-label">備註</div>
                <p className="section-text section-muted">
                  系統會背景紀錄行為。所有資料記錄於 audit trail,protocol 公開後可獨立驗算。
                </p>
              </div>
            </div>

            <footer className="onboarding-footer">
              <button type="button" className="onboarding-start" onClick={onDismiss}>
                已了解,開始任務 →
              </button>
            </footer>
          </motion.section>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
