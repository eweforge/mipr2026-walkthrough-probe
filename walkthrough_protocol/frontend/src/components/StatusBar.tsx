import type { SessionSnapshot } from "../lib/types";

interface Props {
  snapshot: SessionSnapshot;
  connected: boolean;
  currentTime: string;
}

export function StatusBar({ snapshot, connected, currentTime }: Props) {
  return (
    <footer className="status-bar">
      <div className="item">
        <span className="label">events</span>
        <span className="value">{snapshot.event_count}</span>
      </div>
      <div className="item">
        <span className="label">interventions</span>
        <span className="value">{snapshot.intervention_count}</span>
      </div>
      <div className="item">
        <span className="label">refs</span>
        <span className="value">{snapshot.reference_browse_count}</span>
      </div>
      <div className="item">
        <span className="label">modality</span>
        <span className="value">{snapshot.modality}</span>
      </div>
      <div className="item" style={{ marginLeft: "auto" }}>
        <span className="label">ws</span>
        <span className="value" style={{ color: connected ? "var(--ink-deep)" : "var(--accent-burgundy)" }}>
          {connected ? "● connected" : "○ disconnected"}
        </span>
      </div>
      <div className="item">
        <span className="value">{currentTime}</span>
      </div>
    </footer>
  );
}
