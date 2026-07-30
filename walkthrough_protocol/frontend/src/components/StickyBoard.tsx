import { useCallback, useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

export interface StickyNote {
  id: string;
  x: number;
  y: number;
  text: string;
  createdAt: number;
  selected?: boolean;
  justification?: string;
}

interface Viewport {
  x: number;
  y: number;
  scale: number;
}

const MIN_SCALE = 0.2;
const MAX_SCALE = 2.5;
const ZOOM_STEP = 1.12;

interface Props {
  phase: 1 | 2;
  notes: StickyNote[];
  onNotesChange: (notes: StickyNote[]) => void;
  onNoteCreate: (id: string, x: number, y: number, ts: number) => void;
  onNoteTextChange: (id: string, text: string, ts: number) => void;
  onNoteMove: (id: string, x: number, y: number, ts: number) => void;
  onNoteDelete: (id: string, textLength: number, ts: number) => void;
  onNoteSelect: (id: string, selected: boolean, ts: number) => void;
  onNoteJustify: (id: string, text: string, ts: number) => void;
  onKeystroke: (ch: string, ts: number) => void;
  onBackspaceBurst: (count: number, ts: number) => void;
  onUndo: (ts: number) => void;
}

const NOTE_W = 200;
const NOTE_H = 140;
const NOTE_COLORS = ["#fdfbf7", "#f4ead1", "#e8f0e7", "#f1e6e8", "#e9eaf0"];
const PHASE2_MAX = 3;

function genId(): string {
  return `note_${Date.now()}_${Math.floor(Math.random() * 10000)}`;
}

function colorForNote(idx: number): string {
  return NOTE_COLORS[idx % NOTE_COLORS.length];
}

export function StickyBoard(props: Props) {
  const {
    phase, notes, onNotesChange,
    onNoteCreate, onNoteTextChange, onNoteMove, onNoteDelete,
    onNoteSelect, onNoteJustify,
    onKeystroke, onBackspaceBurst, onUndo,
  } = props;

  const boardRef = useRef<HTMLDivElement | null>(null);
  const dragRef = useRef<{ id: string; offsetX: number; offsetY: number } | null>(null);
  const panStartRef = useRef<{ screen: { x: number; y: number }; viewport: Viewport } | null>(null);
  const spaceHeld = useRef(false);
  const [viewport, setViewport] = useState<Viewport>({ x: 0, y: 0, scale: 1 });
  const [editingId, setEditingId] = useState<string | null>(null);
  // backspace aggregation per session
  const backspaceCountRef = useRef(0);
  const backspaceTimerRef = useRef<number | null>(null);
  // IME guard 改用 browser-driven e.nativeEvent.isComposing(自己 ref 會卡住)

  const selectedCount = notes.filter((n) => n.selected).length;

  // Transform screen pixel (relative to board container) → canvas absolute coord
  const screenToCanvas = useCallback(
    (sx: number, sy: number) => ({
      x: (sx - viewport.x) / viewport.scale,
      y: (sy - viewport.y) / viewport.scale,
    }),
    [viewport]
  );

  // Track Space key for pan-with-space-drag
  useEffect(() => {
    const onDown = (e: KeyboardEvent) => {
      // Ignore if user typing in textarea
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === "TEXTAREA" || tag === "INPUT") return;
      if (e.code === "Space" && !spaceHeld.current) {
        spaceHeld.current = true;
        if (boardRef.current) boardRef.current.style.cursor = "grab";
        e.preventDefault();
      }
    };
    const onUp = (e: KeyboardEvent) => {
      if (e.code === "Space") {
        spaceHeld.current = false;
        if (boardRef.current) boardRef.current.style.cursor = "";
      }
    };
    window.addEventListener("keydown", onDown);
    window.addEventListener("keyup", onUp);
    return () => {
      window.removeEventListener("keydown", onDown);
      window.removeEventListener("keyup", onUp);
    };
  }, []);

  const flushBackspace = useCallback(() => {
    if (backspaceCountRef.current > 0) {
      onBackspaceBurst(backspaceCountRef.current, Date.now());
    }
    backspaceCountRef.current = 0;
    backspaceTimerRef.current = null;
  }, [onBackspaceBurst]);

  // Double-click empty board → create note at canvas coord
  const handleBoardDoubleClick = (e: React.MouseEvent<HTMLDivElement>) => {
    if (phase !== 1) return;
    // Only on board background / notes-layer, not on a note
    const target = e.target as HTMLElement;
    if (!target.classList.contains("sticky-board") && !target.classList.contains("notes-layer")) return;
    if (!boardRef.current) return;
    const rect = boardRef.current.getBoundingClientRect();
    const sx = e.clientX - rect.left;
    const sy = e.clientY - rect.top;
    const canvasPt = screenToCanvas(sx, sy);
    const id = genId();
    const ts = Date.now();
    const newNote: StickyNote = {
      id,
      x: canvasPt.x - NOTE_W / 2,
      y: canvasPt.y - NOTE_H / 2,
      text: "",
      createdAt: ts,
    };
    onNotesChange([...notes, newNote]);
    onNoteCreate(id, newNote.x, newNote.y, ts);
    setEditingId(id);
  };

  // Pan: space+drag or middle-mouse on board background
  const handleBoardPointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
    const target = e.target as HTMLElement;
    const onBg = target.classList.contains("sticky-board") || target.classList.contains("notes-layer");
    if (!onBg) return;
    if (e.button === 1 || spaceHeld.current) {
      panStartRef.current = {
        screen: { x: e.clientX, y: e.clientY },
        viewport: { ...viewport },
      };
      if (boardRef.current) boardRef.current.style.cursor = "grabbing";
      e.currentTarget.setPointerCapture(e.pointerId);
      e.preventDefault();
    }
  };

  const handleBoardPointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!panStartRef.current) return;
    const dx = e.clientX - panStartRef.current.screen.x;
    const dy = e.clientY - panStartRef.current.screen.y;
    setViewport({
      ...panStartRef.current.viewport,
      x: panStartRef.current.viewport.x + dx,
      y: panStartRef.current.viewport.y + dy,
    });
  };

  const handleBoardPointerUp = (e: React.PointerEvent<HTMLDivElement>) => {
    if (panStartRef.current) {
      e.currentTarget.releasePointerCapture?.(e.pointerId);
      panStartRef.current = null;
      if (boardRef.current) boardRef.current.style.cursor = spaceHeld.current ? "grab" : "";
    }
  };

  // Zoom anchored at cursor (Cmd+wheel or trackpad pinch)
  const zoomAt = useCallback((screenPt: { x: number; y: number }, factor: number) => {
    setViewport((v) => {
      const newScale = Math.min(MAX_SCALE, Math.max(MIN_SCALE, v.scale * factor));
      const actualFactor = newScale / v.scale;
      return {
        scale: newScale,
        x: screenPt.x - (screenPt.x - v.x) * actualFactor,
        y: screenPt.y - (screenPt.y - v.y) * actualFactor,
      };
    });
  }, []);

  const handleBoardWheel = (e: React.WheelEvent<HTMLDivElement>) => {
    if (!boardRef.current) return;
    const rect = boardRef.current.getBoundingClientRect();
    const sp = { x: e.clientX - rect.left, y: e.clientY - rect.top };
    if (e.ctrlKey || e.metaKey) {
      e.preventDefault();
      const factor = e.deltaY < 0 ? ZOOM_STEP : 1 / ZOOM_STEP;
      zoomAt(sp, factor);
    } else if (e.shiftKey) {
      e.preventDefault();
      setViewport((v) => ({ ...v, x: v.x - e.deltaY }));
    } else {
      // trackpad two-finger pan
      e.preventDefault();
      setViewport((v) => ({ ...v, x: v.x - e.deltaX, y: v.y - e.deltaY }));
    }
  };

  const zoomCenter = (factor: number) => {
    if (!boardRef.current) return;
    const rect = boardRef.current.getBoundingClientRect();
    zoomAt({ x: rect.width / 2, y: rect.height / 2 }, factor);
  };

  const resetView = () => setViewport({ x: 0, y: 0, scale: 1 });

  const fitToContent = () => {
    if (notes.length === 0) {
      resetView();
      return;
    }
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const n of notes) {
      if (n.x < minX) minX = n.x;
      if (n.y < minY) minY = n.y;
      if (n.x + NOTE_W > maxX) maxX = n.x + NOTE_W;
      if (n.y + NOTE_H > maxY) maxY = n.y + NOTE_H;
    }
    if (!boardRef.current) return;
    const rect = boardRef.current.getBoundingClientRect();
    const padding = 60;
    const w = maxX - minX + padding * 2;
    const h = maxY - minY + padding * 2;
    const scale = Math.min(rect.width / w, rect.height / h, 1);
    setViewport({
      scale,
      x: rect.width / 2 - ((minX + maxX) / 2) * scale,
      y: rect.height / 2 - ((minY + maxY) / 2) * scale,
    });
  };

  const handleNotePointerDown = (e: React.PointerEvent, note: StickyNote) => {
    if (phase !== 1) return; // no drag in phase II
    if ((e.target as HTMLElement).tagName === "TEXTAREA") return;
    if ((e.target as HTMLElement).closest(".note-delete")) return;
    e.stopPropagation();
    const noteEl = e.currentTarget as HTMLDivElement;
    const noteRect = noteEl.getBoundingClientRect();
    dragRef.current = {
      id: note.id,
      offsetX: e.clientX - noteRect.left,
      offsetY: e.clientY - noteRect.top,
    };
    noteEl.setPointerCapture(e.pointerId);
  };

  const handleNotePointerMove = (e: React.PointerEvent) => {
    if (!dragRef.current || !boardRef.current) return;
    const board = boardRef.current.getBoundingClientRect();
    // Convert screen pointer → canvas coords, accounting for note's grab offset
    const screenX = e.clientX - board.left;
    const screenY = e.clientY - board.top;
    const canvasPt = screenToCanvas(screenX, screenY);
    const newX = canvasPt.x - dragRef.current.offsetX / viewport.scale;
    const newY = canvasPt.y - dragRef.current.offsetY / viewport.scale;
    onNotesChange(
      notes.map((n) =>
        n.id === dragRef.current!.id ? { ...n, x: newX, y: newY } : n
      )
    );
  };

  const handleNotePointerUp = (e: React.PointerEvent, note: StickyNote) => {
    if (!dragRef.current) return;
    (e.currentTarget as HTMLDivElement).releasePointerCapture?.(e.pointerId);
    const id = dragRef.current.id;
    const final = notes.find((n) => n.id === id);
    dragRef.current = null;
    if (final) onNoteMove(id, final.x, final.y, Date.now());
  };

  const handleNoteClick = (note: StickyNote) => {
    if (phase !== 2) return;
    // editingId 是 phase 1 編輯狀態追蹤(textarea focus / 新建 note autoFocus)。
    // Phase 2 不應該檢查 editingId — 它會在 phase 邊界遺留為「last edited note id」,
    // 導致那個 note(通常是 user 最後創建的)在 phase 2 永遠 click 不下去(LC-E11 root cause)。
    // toggle select
    if (note.selected) {
      onNotesChange(notes.map((n) => (n.id === note.id ? { ...n, selected: false } : n)));
      onNoteSelect(note.id, false, Date.now());
    } else if (selectedCount < PHASE2_MAX) {
      onNotesChange(notes.map((n) => (n.id === note.id ? { ...n, selected: true } : n)));
      onNoteSelect(note.id, true, Date.now());
    }
  };

  const handleNoteTextChange = (id: string, text: string) => {
    onNotesChange(notes.map((n) => (n.id === id ? { ...n, text } : n)));
  };

  const handleNoteTextBlur = (id: string, text: string) => {
    onNoteTextChange(id, text, Date.now());
  };

  const handleNoteKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    // Capture backspace + undo for FSM emotion signals
    if (e.key === "Backspace") {
      backspaceCountRef.current += 1;
      if (backspaceTimerRef.current !== null) window.clearTimeout(backspaceTimerRef.current);
      backspaceTimerRef.current = window.setTimeout(flushBackspace, 500);
      return;
    }
    if ((e.metaKey || e.ctrlKey) && !e.shiftKey && e.key.toLowerCase() === "z") {
      onUndo(Date.now());
      return;
    }
  };

  const handleNoteKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key && e.key.length === 1) {
      onKeystroke(e.key, Date.now());
    } else if (e.key === "Enter") {
      onKeystroke("\n", Date.now());
    }
  };

  const handleNoteCompositionEnd = (
    e: React.CompositionEvent<HTMLTextAreaElement>,
    id: string,
  ) => {
    // 確保 IME 組字完成後 DOM 值同步回 React state(部分 browser onChange 順序未必含 final value)
    handleNoteTextChange(id, e.currentTarget.value);
    const ts = Date.now();
    for (const ch of e.data) onKeystroke(ch, ts);
  };

  const handleDeleteNote = (id: string, text: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (phase !== 1) return; // can't delete in phase II to preserve trace
    onNotesChange(notes.filter((n) => n.id !== id));
    onNoteDelete(id, text.length, Date.now());
  };

  const handleJustificationChange = (id: string, text: string) => {
    onNotesChange(notes.map((n) => (n.id === id ? { ...n, justification: text } : n)));
  };

  const handleJustificationBlur = (id: string, text: string) => {
    onNoteJustify(id, text, Date.now());
  };

  const handleAddButton = () => {
    if (phase !== 1 || !boardRef.current) return;
    const id = genId();
    const ts = Date.now();
    // Place new note at center of current viewport
    const rect = boardRef.current.getBoundingClientRect();
    const centerCanvas = screenToCanvas(rect.width / 2, rect.height / 2);
    // Stagger slightly so notes don't perfectly overlap
    const stagger = (notes.length % 6) * 14;
    const x = centerCanvas.x - NOTE_W / 2 + stagger;
    const y = centerCanvas.y - NOTE_H / 2 + stagger;
    const newNote: StickyNote = { id, x, y, text: "", createdAt: ts };
    onNotesChange([...notes, newNote]);
    onNoteCreate(id, x, y, ts);
    setEditingId(id);
  };

  // Cleanup timer
  useEffect(() => {
    return () => {
      if (backspaceTimerRef.current !== null) window.clearTimeout(backspaceTimerRef.current);
    };
  }, []);

  const selectedNotes = notes.filter((n) => n.selected);

  return (
    <div className="sticky-board-wrap">
      <div className="sticky-toolbar">
        <span className="toolbar-label">{phase === 1 ? "phase I 發散" : "phase II 聚斂"}</span>
        {phase === 1 ? (
          <>
            <button type="button" className="tool primary" onClick={handleAddButton}>
              ＋ 新增便利貼
            </button>
            <span className="toolbar-hint">雙擊空白 · 拖曳移動 · 空白鍵+拖曳/兩指拖曳平移 · Cmd+滾輪縮放</span>
          </>
        ) : (
          <span className="toolbar-hint">
            點便利貼選 / 取消(最多 {PHASE2_MAX} 個)— 已選{" "}
            <strong style={{ color: "var(--accent-burgundy)" }}>
              {selectedCount}/{PHASE2_MAX}
            </strong>
          </span>
        )}
        <div className="toolbar-spacer" />
        <span className="toolbar-divider" />
        <button type="button" className="tool" onClick={() => zoomCenter(1 / ZOOM_STEP)} title="縮小">
          −
        </button>
        <span className="toolbar-zoom">{Math.round(viewport.scale * 100)}%</span>
        <button type="button" className="tool" onClick={() => zoomCenter(ZOOM_STEP)} title="放大">
          ＋
        </button>
        <button type="button" className="tool" onClick={fitToContent} title="符合內容" disabled={notes.length === 0}>
          ⤢ fit
        </button>
        <button type="button" className="tool" onClick={resetView} title="重設視圖">
          ⟲ reset
        </button>
        <span className="toolbar-count">{notes.length} 個訊號</span>
      </div>

      <div
        className="sticky-board"
        ref={boardRef}
        onDoubleClick={handleBoardDoubleClick}
        onPointerDown={handleBoardPointerDown}
        onPointerMove={handleBoardPointerMove}
        onPointerUp={handleBoardPointerUp}
        onPointerLeave={handleBoardPointerUp}
        onWheel={handleBoardWheel}
        style={{
          backgroundPosition: `${viewport.x}px ${viewport.y}px`,
          backgroundSize: `${24 * viewport.scale}px ${24 * viewport.scale}px`,
        }}
      >
        {notes.length === 0 && phase === 1 && (
          <div className="sticky-empty-hint">
            <div className="hint-icon">＋</div>
            <div className="hint-text">
              雙擊空白處 / 按上方「新增便利貼」<br />
              開始列舉環境訊號(不設下限,白板可平移/縮放)
            </div>
          </div>
        )}
        <div
          className="notes-layer"
          style={{
            transform: `translate(${viewport.x}px, ${viewport.y}px) scale(${viewport.scale})`,
            transformOrigin: "0 0",
          }}
        >
          <AnimatePresence>
            {notes.map((note, idx) => (
              <motion.div
                key={note.id}
                className={`sticky-note${note.selected ? " selected" : ""}${phase === 2 && !note.selected && selectedCount >= PHASE2_MAX ? " dimmed" : ""}${phase === 2 ? " selectable" : ""}`}
                style={{
                  left: note.x,
                  top: note.y,
                  width: NOTE_W,
                  minHeight: NOTE_H,
                  background: colorForNote(idx),
                }}
                initial={{ scale: 0.92, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.92, opacity: 0 }}
                transition={{ type: "spring", stiffness: 260, damping: 22 }}
                onPointerDown={(e) => handleNotePointerDown(e, note)}
                onPointerMove={handleNotePointerMove}
                onPointerUp={(e) => handleNotePointerUp(e, note)}
                onClick={() => handleNoteClick(note)}
              >
                {phase === 1 && (
                  <button
                    type="button"
                    className="note-delete"
                    onClick={(e) => handleDeleteNote(note.id, note.text, e)}
                    title="刪除"
                    tabIndex={-1}
                  >
                    ✕
                  </button>
                )}
                <textarea
                  className="note-textarea"
                  value={note.text}
                  placeholder={phase === 1 ? "一個訊號……" : ""}
                  readOnly={phase === 2}
                  onChange={(e) => {
                    // 用 browser-driven isComposing(可靠,不會卡住),IME 組字中跳過 update
                    if ((e.nativeEvent as InputEvent).isComposing) return;
                    handleNoteTextChange(note.id, e.target.value);
                  }}
                  onBlur={(e) => handleNoteTextBlur(note.id, e.target.value)}
                  onKeyDown={phase === 1 ? handleNoteKeyDown : undefined}
                  onKeyPress={phase === 1 ? handleNoteKeyPress : undefined}
                  onCompositionEnd={phase === 1 ? (e) => handleNoteCompositionEnd(e, note.id) : undefined}
                  onFocus={phase === 1 ? () => setEditingId(note.id) : undefined}
                  autoFocus={editingId === note.id && phase === 1}
                  // Phase 1:點 textarea 等於 focus 編輯,需要 stopPropagation 避免觸發 note drag
                  // Phase 2:textarea 是 readOnly,點 textarea 應該等同於選 note,**不能** stopPropagation
                  onClick={phase === 1 ? (e) => e.stopPropagation() : undefined}
                  onPointerDown={phase === 1 ? (e) => e.stopPropagation() : undefined}
                  // Phase 2 readOnly 時把指針事件設為 none,讓 click 直接打到 note div
                  style={phase === 2 ? { pointerEvents: "none" } : undefined}
                />
                {note.selected && (
                  <div className="note-rank">{notes.filter(n => n.selected && n.createdAt <= note.createdAt).length}</div>
                )}
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      </div>

      {phase === 2 && selectedNotes.length > 0 && (
        <div className="justification-panel">
          <div className="justification-header">說明選擇理由</div>
          <div className="justification-list">
            {selectedNotes.map((note) => (
              <div key={note.id} className="justification-item">
                <div className="justification-note">
                  <span className="note-summary">{note.text || "(無內容)"}</span>
                </div>
                <textarea
                  className="justification-textarea"
                  placeholder="為什麼挑這個訊號?用一兩句說明……"
                  value={note.justification ?? ""}
                  onChange={(e) => {
                    if ((e.nativeEvent as InputEvent).isComposing) return;
                    handleJustificationChange(note.id, e.target.value);
                  }}
                  onBlur={(e) => handleJustificationBlur(note.id, e.target.value)}
                  onKeyDown={handleNoteKeyDown}
                  onKeyPress={handleNoteKeyPress}
                  onCompositionEnd={(e) => {
                    handleJustificationChange(note.id, e.currentTarget.value);
                    for (const ch of e.data) onKeystroke(ch, Date.now());
                  }}
                />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
