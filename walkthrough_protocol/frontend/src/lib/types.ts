export interface RunConfig {
  run_id: string;
  persona: "P01" | "P02";
  condition: "baseline" | "intervention";
  test_mode?: boolean;
}

export interface SessionSnapshot {
  run_id: string;
  persona: string;
  condition: string;
  phase: 1 | 2;
  modality: "text" | "sketch" | "diagram";
  fsm_state: string;
  event_count: number;
  intervention_count: number;
  reference_browse_count: number;
}

export interface InterventionPayload {
  intervention_id: string;
  text: string;
  modality: string;
  timestamp_ms: number;
}

export type WalkthroughIncoming =
  | { type: "state"; snapshot: SessionSnapshot }
  | ({ type: "intervention" } & InterventionPayload)
  | { type: "end_acknowledged" }
  | { type: "pong" };

export type WalkthroughOutgoing =
  | { type: "keystroke"; char: string; timestamp_ms: number }
  | { type: "modality_switch"; to: string; timestamp_ms: number }
  | { type: "reference_open"; ref_type: string; timestamp_ms: number }
  | { type: "phase_transition"; timestamp_ms: number }
  | { type: "stroke"; modality: "sketch" | "diagram"; stroke_count: number; timestamp_ms: number }
  | { type: "backspace"; count: number; timestamp_ms: number }
  | { type: "undo"; timestamp_ms: number }
  | { type: "viewport_change"; modality: "sketch" | "diagram"; viewport: { x: number; y: number; scale: number }; timestamp_ms: number }
  | { type: "note_create"; note_id: string; x: number; y: number; timestamp_ms: number }
  | { type: "note_text"; note_id: string; text: string; timestamp_ms: number }
  | { type: "note_move"; note_id: string; x: number; y: number; timestamp_ms: number }
  | { type: "note_delete"; note_id: string; text_length: number; timestamp_ms: number }
  | { type: "note_select"; note_id: string; selected: boolean; timestamp_ms: number }
  | { type: "note_justify"; note_id: string; text: string; timestamp_ms: number }
  | { type: "intervention_response"; intervention_id: string; response: "accept" | "ignore" | "modify"; timestamp_ms: number }
  | { type: "end_run" }
  | { type: "ping" };

export interface InterviewQuestion {
  action: "提問" | "追問" | "下一題" | "結束";
  question_id: string | null;
  text: string | null;
}
