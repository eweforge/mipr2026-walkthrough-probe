import type { SessionSnapshot } from "../lib/types";

interface Props {
  snapshot: SessionSnapshot;
}

const PHASE_LABEL: Record<number, string> = {
  1: "PHASE I · 發散",
  2: "PHASE II · 聚斂",
};

export function Banner({ snapshot }: Props) {
  return (
    <header className="banner">
      <h1>
        {snapshot.persona}
        <span className="sep">·</span>
        <span className="condition">{snapshot.condition}</span>
        <span className="sep">·</span>
        <span className="phase">{PHASE_LABEL[snapshot.phase] ?? `PHASE ${snapshot.phase}`}</span>
      </h1>
      <div className="underline" />
    </header>
  );
}
