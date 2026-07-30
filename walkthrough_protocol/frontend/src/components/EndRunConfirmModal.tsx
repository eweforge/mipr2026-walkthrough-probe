import { AnimatePresence, motion } from "framer-motion";

interface Props {
  visible: boolean;
  phase: 1 | 2;
  notesCount: number;
  onCancel: () => void;
  onConfirm: () => void;
}

export function EndRunConfirmModal({ visible, phase, notesCount, onCancel, onConfirm }: Props) {
  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          className="confirm-backdrop"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.18 }}
          onClick={onCancel}
        >
          <motion.section
            className="confirm-panel"
            initial={{ y: 16, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: 8, opacity: 0 }}
            transition={{ type: "spring", stiffness: 260, damping: 26 }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="confirm-eyebrow">確認</div>
            <h2 className="confirm-title">結束此 run?</h2>
            <p className="confirm-body">
              你目前在 <strong>Phase {phase === 1 ? "I" : "II"}</strong>,
              已列 <strong>{notesCount}</strong> 個訊號。
            </p>
            {phase === 1 && (
              <p className="confirm-caveat">
                ⚠ 你尚未進入 Phase II(聚斂)。若這是預期外的點擊,請按取消繼續任務,
                或先按 <code>→ enter phase II</code>。
              </p>
            )}
            <div className="confirm-actions">
              <button type="button" className="confirm-cancel" onClick={onCancel}>
                取消,繼續任務
              </button>
              <button type="button" className="confirm-end" onClick={onConfirm}>
                確定結束
              </button>
            </div>
          </motion.section>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
