import { useState } from "react";
import { SketchCanvas, type Stroke, type Viewport } from "./SketchCanvas";
import { StickyBoard, type StickyNote } from "./StickyBoard";
import { getTaskPrompt } from "../lib/taskPrompts";

interface Props {
  modality: "text" | "sketch" | "diagram";
  phase: 1 | 2;
  testMode?: boolean;
  notes: StickyNote[];
  onNotesChange: (notes: StickyNote[]) => void;
  onKeystroke: (ch: string, ts: number) => void;
  onStroke: (modality: "sketch" | "diagram", strokeCount: number, ts: number) => void;
  onBackspaceBurst: (count: number, ts: number) => void;
  onUndo: (ts: number) => void;
  onViewportChange?: (modality: "sketch" | "diagram", viewport: Viewport) => void;
  onNoteCreate: (id: string, x: number, y: number, ts: number) => void;
  onNoteTextChange: (id: string, text: string, ts: number) => void;
  onNoteMove: (id: string, x: number, y: number, ts: number) => void;
  onNoteDelete: (id: string, textLength: number, ts: number) => void;
  onNoteSelect: (id: string, selected: boolean, ts: number) => void;
  onNoteJustify: (id: string, text: string, ts: number) => void;
}

export function ModalitySwitcher({
  modality, phase, testMode, notes, onNotesChange,
  onKeystroke, onStroke, onBackspaceBurst, onUndo, onViewportChange,
  onNoteCreate, onNoteTextChange, onNoteMove, onNoteDelete,
  onNoteSelect, onNoteJustify,
}: Props) {
  const prompt = getTaskPrompt(testMode);
  const [sketchStrokes, setSketchStrokes] = useState<Stroke[]>([]);
  const [diagramStrokes, setDiagramStrokes] = useState<Stroke[]>([]);

  return (
    <section className="task-editor">
      <div className="task-prompt">
        <div className="question">{prompt.question}</div>
        <div className="phase-instruction">
          {phase === 1 ? prompt.phase1Instruction : prompt.phase2Instruction}
        </div>
      </div>

      <div className="editor-frame">
        {modality === "text" && (
          <StickyBoard
            phase={phase}
            notes={notes}
            onNotesChange={onNotesChange}
            onNoteCreate={onNoteCreate}
            onNoteTextChange={onNoteTextChange}
            onNoteMove={onNoteMove}
            onNoteDelete={onNoteDelete}
            onNoteSelect={onNoteSelect}
            onNoteJustify={onNoteJustify}
            onKeystroke={onKeystroke}
            onBackspaceBurst={onBackspaceBurst}
            onUndo={onUndo}
          />
        )}

        <SketchCanvas
          visible={modality === "sketch"}
          mode="sketch"
          initialStrokes={sketchStrokes}
          onStrokesChange={setSketchStrokes}
          onStrokeComplete={(count) => onStroke("sketch", count, Date.now())}
          onViewportChange={(vp) => onViewportChange?.("sketch", vp)}
        />

        <SketchCanvas
          visible={modality === "diagram"}
          mode="diagram"
          initialStrokes={diagramStrokes}
          onStrokesChange={setDiagramStrokes}
          onStrokeComplete={(count) => onStroke("diagram", count, Date.now())}
          onViewportChange={(vp) => onViewportChange?.("diagram", vp)}
        />
      </div>
    </section>
  );
}
