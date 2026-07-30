import { useCallback, useEffect, useRef, useState } from "react";
import { Banner } from "./components/Banner";
import { ModalitySwitcher } from "./components/ModalitySwitcher";
import { SidePanel } from "./components/SidePanel";
import { Intervention } from "./components/Intervention";
import { StatusBar } from "./components/StatusBar";
import { InterviewView } from "./components/InterviewView";
import { ReferenceModal } from "./components/ReferenceModal";
import { OnboardingModal } from "./components/OnboardingModal";
import { EndRunConfirmModal } from "./components/EndRunConfirmModal";
import { WalkthroughSocket } from "./lib/websocket";
import type { RunConfig, SessionSnapshot, InterventionPayload } from "./lib/types";
import type { Viewport } from "./components/SketchCanvas";
import type { StickyNote } from "./components/StickyBoard";

type View = "loading" | "walkthrough" | "interview";
type RefType = "text_doc" | "image";

const DEFAULT_SNAPSHOT: SessionSnapshot = {
  run_id: "",
  persona: "P01",
  condition: "baseline",
  phase: 1,
  modality: "text",
  fsm_state: "BASELINE",
  event_count: 0,
  intervention_count: 0,
  reference_browse_count: 0,
};

function formatTime(d: Date): string {
  const pad = (n: number) => n.toString().padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}  ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

export default function App() {
  const [view, setView] = useState<View>("loading");
  const [config, setConfig] = useState<RunConfig | null>(null);
  const [snapshot, setSnapshot] = useState<SessionSnapshot>(DEFAULT_SNAPSHOT);
  const [connected, setConnected] = useState(false);
  const [intervention, setIntervention] = useState<InterventionPayload | null>(null);
  const [refModal, setRefModal] = useState<RefType | null>(null);
  const [now, setNow] = useState(() => formatTime(new Date()));
  const [showOnboarding, setShowOnboarding] = useState(true);
  const [showEndConfirm, setShowEndConfirm] = useState(false);
  const [notes, setNotes] = useState<StickyNote[]>([]);
  const wsRef = useRef<WalkthroughSocket | null>(null);
  const viewportDebounceRef = useRef<number | null>(null);

  useEffect(() => {
    const t = setInterval(() => setNow(formatTime(new Date())), 30_000);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    fetch("/api/config")
      .then((r) => r.json())
      .then((cfg: RunConfig) => {
        setConfig(cfg);
        setSnapshot((s) => ({ ...s, run_id: cfg.run_id, persona: cfg.persona, condition: cfg.condition }));
        const ws = new WalkthroughSocket("/ws");
        wsRef.current = ws;
        ws.onOpen(() => {
          setConnected(true);
          setView("walkthrough");
        });
        ws.onClose(() => setConnected(false));
        ws.onMessage((msg) => {
          if (msg.type === "state") {
            setSnapshot(msg.snapshot);
          } else if (msg.type === "intervention") {
            setIntervention({
              intervention_id: msg.intervention_id,
              text: msg.text,
              modality: msg.modality,
              timestamp_ms: msg.timestamp_ms,
            });
          } else if (msg.type === "end_acknowledged") {
            ws.close();
            setView("interview");
          }
        });
        ws.connect();
      })
      .catch((err) => console.error("config load failed", err));
  }, []);

  const send = useCallback((msg: Record<string, unknown>) => {
    wsRef.current?.send(msg);
  }, []);

  const sendKeystroke = useCallback((ch: string, ts: number) => {
    send({ type: "keystroke", char: ch, timestamp_ms: ts });
  }, [send]);

  const sendStroke = useCallback((modality: "sketch" | "diagram", count: number, ts: number) => {
    send({ type: "stroke", modality, stroke_count: count, timestamp_ms: ts });
  }, [send]);

  const sendModalitySwitch = useCallback((to: "text" | "sketch" | "diagram") => {
    send({ type: "modality_switch", to, timestamp_ms: Date.now() });
  }, [send]);

  const handleReferenceOpen = useCallback((refType: RefType) => {
    send({ type: "reference_open", ref_type: refType, timestamp_ms: Date.now() });
    setRefModal(refType);
  }, [send]);

  const sendPhaseTransition = useCallback(() => {
    send({ type: "phase_transition", timestamp_ms: Date.now() });
  }, [send]);

  const requestEndRun = useCallback(() => {
    setShowEndConfirm(true);
  }, []);

  const confirmEndRun = useCallback(() => {
    setShowEndConfirm(false);
    send({ type: "end_run" });
  }, [send]);

  const cancelEndRun = useCallback(() => setShowEndConfirm(false), []);

  const sendBackspaceBurst = useCallback((count: number, ts: number) => {
    send({ type: "backspace", count, timestamp_ms: ts });
  }, [send]);

  const sendUndo = useCallback((ts: number) => {
    send({ type: "undo", timestamp_ms: ts });
  }, [send]);

  const sendViewportChange = useCallback((modality: "sketch" | "diagram", vp: Viewport) => {
    if (viewportDebounceRef.current !== null) {
      window.clearTimeout(viewportDebounceRef.current);
    }
    viewportDebounceRef.current = window.setTimeout(() => {
      send({
        type: "viewport_change",
        modality,
        viewport: { x: vp.x, y: vp.y, scale: vp.scale },
        timestamp_ms: Date.now(),
      });
      viewportDebounceRef.current = null;
    }, 800);
  }, [send]);

  // Note events
  const sendNoteCreate = useCallback((id: string, x: number, y: number, ts: number) => {
    send({ type: "note_create", note_id: id, x, y, timestamp_ms: ts });
  }, [send]);
  const sendNoteText = useCallback((id: string, text: string, ts: number) => {
    send({ type: "note_text", note_id: id, text, timestamp_ms: ts });
  }, [send]);
  const sendNoteMove = useCallback((id: string, x: number, y: number, ts: number) => {
    send({ type: "note_move", note_id: id, x, y, timestamp_ms: ts });
  }, [send]);
  const sendNoteDelete = useCallback((id: string, len: number, ts: number) => {
    send({ type: "note_delete", note_id: id, text_length: len, timestamp_ms: ts });
  }, [send]);
  const sendNoteSelect = useCallback((id: string, selected: boolean, ts: number) => {
    send({ type: "note_select", note_id: id, selected, timestamp_ms: ts });
  }, [send]);
  const sendNoteJustify = useCallback((id: string, text: string, ts: number) => {
    send({ type: "note_justify", note_id: id, text, timestamp_ms: ts });
  }, [send]);

  const sendInterventionResponse = useCallback(
    (interventionId: string, response: "accept" | "ignore" | "modify") => {
      send({
        type: "intervention_response",
        intervention_id: interventionId,
        response,
        timestamp_ms: Date.now(),
      });
    },
    [send]
  );

  const dismissIntervention = useCallback(() => setIntervention(null), []);
  const closeRefModal = useCallback(() => setRefModal(null), []);

  if (view === "loading") {
    return <div className="loading">connecting to session...</div>;
  }

  if (view === "interview") {
    const interviewScenarioCode = config?.test_mode ? "TEST-LUNCH" : "SC02-EC";
    const interviewStudyLabel = config?.test_mode ? "TEST · " : "RESEARCH STUDY · ";
    return (
      <div className="app">
        <header className="meta-strip">
          <span className="study">{interviewStudyLabel}{interviewScenarioCode}</span>
          <span>{config?.run_id} · {snapshot.persona} · {snapshot.condition}</span>
        </header>
        <div style={{ gridColumn: "1 / -1", gridRow: "2 / span 2", overflow: "hidden" }}>
          <InterviewView />
        </div>
        <footer className="status-bar">
          <div className="item">
            <span className="label">phase</span>
            <span className="value">interview</span>
          </div>
          <div className="item" style={{ marginLeft: "auto" }}>
            <span className="value">{now}</span>
          </div>
        </footer>
      </div>
    );
  }

  return (
    <div className="app" style={{ position: "relative" }}>
      <OnboardingModal
        config={config}
        visible={showOnboarding}
        onDismiss={() => setShowOnboarding(false)}
      />
      <EndRunConfirmModal
        visible={showEndConfirm}
        phase={snapshot.phase}
        notesCount={notes.length}
        onCancel={cancelEndRun}
        onConfirm={confirmEndRun}
      />
      <Intervention
        intervention={intervention}
        onResponse={sendInterventionResponse}
        onDismiss={dismissIntervention}
      />
      <ReferenceModal refType={refModal} onClose={closeRefModal} />
      <header className="meta-strip">
        <span className="study">
          {config?.test_mode ? "TEST · TEST-LUNCH" : "RESEARCH STUDY · SC02-EC"}
          {config?.test_mode && <span className="test-badge">TEST MODE</span>}
        </span>
        <span>{config?.run_id}</span>
      </header>
      <Banner snapshot={snapshot} />
      <main className="main">
        <ModalitySwitcher
          modality={snapshot.modality}
          phase={snapshot.phase}
          testMode={config?.test_mode}
          notes={notes}
          onNotesChange={setNotes}
          onKeystroke={sendKeystroke}
          onStroke={sendStroke}
          onBackspaceBurst={sendBackspaceBurst}
          onUndo={sendUndo}
          onViewportChange={sendViewportChange}
          onNoteCreate={sendNoteCreate}
          onNoteTextChange={sendNoteText}
          onNoteMove={sendNoteMove}
          onNoteDelete={sendNoteDelete}
          onNoteSelect={sendNoteSelect}
          onNoteJustify={sendNoteJustify}
        />
        <SidePanel
          snapshot={snapshot}
          onModalitySwitch={sendModalitySwitch}
          onReferenceOpen={handleReferenceOpen}
          onPhaseTransition={sendPhaseTransition}
          onEndRun={requestEndRun}
        />
      </main>
      <StatusBar snapshot={snapshot} connected={connected} currentTime={now} />
    </div>
  );
}
