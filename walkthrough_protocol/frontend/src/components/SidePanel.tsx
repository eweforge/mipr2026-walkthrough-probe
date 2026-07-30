import type { SessionSnapshot } from "../lib/types";

interface Props {
  snapshot: SessionSnapshot;
  onModalitySwitch: (to: "text" | "sketch" | "diagram") => void;
  onReferenceOpen: (refType: "text_doc" | "image") => void;
  onPhaseTransition: () => void;
  onEndRun: () => void;
}

const MODALITIES: Array<"text" | "sketch" | "diagram"> = ["text", "sketch", "diagram"];
const REFERENCES: Array<"text_doc" | "image"> = ["text_doc", "image"];

const MODALITY_LABEL: Record<string, string> = {
  text: "文字",
  sketch: "草圖",
  diagram: "圖表",
};

const REFERENCE_LABEL: Record<string, string> = {
  text_doc: "文獻摘要",
  image: "圖像參考",
};

export function SidePanel({
  snapshot,
  onModalitySwitch,
  onReferenceOpen,
  onPhaseTransition,
  onEndRun,
}: Props) {
  return (
    <aside className="side-panel">
      <div className="side-section">
        <h3>State</h3>
        <div className="state-value">{snapshot.fsm_state}</div>
      </div>

      <div className="side-section">
        <h3>Modality</h3>
        <ul className="option-list">
          {MODALITIES.map((m) => (
            <li key={m}>
              <button
                type="button"
                className={snapshot.modality === m ? "active" : ""}
                onClick={() => onModalitySwitch(m)}
              >
                <span className="marker">{snapshot.modality === m ? "◉" : "○"}</span>
                <span>{m} · {MODALITY_LABEL[m]}</span>
              </button>
            </li>
          ))}
        </ul>
      </div>

      <div className="side-section">
        <h3>Reference</h3>
        <ul className="option-list">
          {REFERENCES.map((r) => (
            <li key={r}>
              <button type="button" onClick={() => onReferenceOpen(r)}>
                <span className="marker">＋</span>
                <span>{r} · {REFERENCE_LABEL[r]}</span>
              </button>
            </li>
          ))}
        </ul>
      </div>

      <div className="side-section side-section-actions" style={{ marginTop: "auto" }}>
        <h3>進行</h3>
        <button
          type="button"
          className="text-action primary-action"
          onClick={onPhaseTransition}
          disabled={snapshot.phase !== 1}
        >
          <span className="arrow">→</span>
          <span>enter phase II</span>
        </button>
        {snapshot.phase === 1 && (
          <p className="action-hint">列得差不多了再進下一階段</p>
        )}
      </div>

      <div className="side-section side-section-danger">
        <div className="action-divider" />
        <button
          type="button"
          className="text-action danger muted"
          onClick={onEndRun}
        >
          <span className="arrow">×</span>
          <span>end run</span>
        </button>
        <p className="action-hint danger-hint">提早結束需確認</p>
      </div>
    </aside>
  );
}
