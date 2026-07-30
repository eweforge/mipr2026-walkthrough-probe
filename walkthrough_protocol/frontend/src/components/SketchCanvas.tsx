import { useEffect, useRef, useState, useCallback } from "react";

interface Props {
  visible: boolean;
  onStrokeComplete: (strokeIndex: number) => void;
  initialStrokes?: Stroke[];
  onStrokesChange?: (strokes: Stroke[]) => void;
  onViewportChange?: (viewport: Viewport) => void;
  mode?: "sketch" | "diagram";
}

interface Point {
  x: number;
  y: number;
}

export interface Stroke {
  points: Point[];
  width: number;
  color: string;
  kind?: "freehand" | "rectangle" | "arrow" | "diamond" | "text";
  text?: string;          // for kind='text'
  fontSize?: number;      // for kind='text', in canvas units
}

type Tool = "freehand" | "rectangle" | "arrow" | "diamond" | "text";

export interface Viewport {
  x: number;     // pan offset
  y: number;
  scale: number; // zoom
}

const SKETCH_COLOR = "#1a1a1a";
const SKETCH_WIDTH = 2.4;
const MIN_SCALE = 0.2;
const MAX_SCALE = 4.0;
const ZOOM_STEP = 1.12;

export function SketchCanvas({
  visible,
  onStrokeComplete,
  initialStrokes = [],
  onStrokesChange,
  onViewportChange,
  mode = "sketch",
}: Props) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const wrapRef = useRef<HTMLDivElement | null>(null);
  const [strokes, setStrokes] = useState<Stroke[]>(initialStrokes);
  const [viewport, setViewport] = useState<Viewport>({ x: 0, y: 0, scale: 1 });
  const [tool, setTool] = useState<Tool>(
    mode === "diagram" ? "rectangle" : "freehand"
  );
  const drawing = useRef(false);
  const panning = useRef(false);
  const panStart = useRef<{ pointer: Point; viewport: Viewport } | null>(null);
  const currentStroke = useRef<Point[]>([]);
  const shapeStart = useRef<Point | null>(null);
  const spaceHeld = useRef(false);
  const dprRef = useRef(1);
  // Text editing overlay: {canvasX, canvasY, value}; null = no active edit
  const [textEditing, setTextEditing] = useState<{
    canvasX: number; canvasY: number; value: string;
  } | null>(null);
  const textInputRef = useRef<HTMLInputElement | null>(null);

  // Transform screen coords -> canvas (absolute) coords
  const toCanvas = useCallback(
    (sx: number, sy: number): Point => ({
      x: (sx - viewport.x) / viewport.scale,
      y: (sy - viewport.y) / viewport.scale,
    }),
    [viewport]
  );

  const redraw = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const dpr = dprRef.current;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Apply DPR scaling first, then viewport transform
    ctx.scale(dpr, dpr);
    ctx.translate(viewport.x, viewport.y);
    ctx.scale(viewport.scale, viewport.scale);

    // Subtle dot grid for spatial anchoring
    drawDotGrid(ctx, canvas.width / dpr, canvas.height / dpr, viewport);

    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    for (const s of strokes) {
      ctx.strokeStyle = s.color;
      ctx.lineWidth = s.width / viewport.scale;
      drawStroke(ctx, s);
    }
  }, [strokes, viewport]);

  // Resize canvas to container
  useEffect(() => {
    const resize = () => {
      const canvas = canvasRef.current;
      const wrap = wrapRef.current;
      if (!canvas || !wrap) return;
      const dpr = window.devicePixelRatio || 1;
      dprRef.current = dpr;
      const rect = wrap.getBoundingClientRect();
      canvas.width = rect.width * dpr;
      canvas.height = rect.height * dpr;
      canvas.style.width = `${rect.width}px`;
      canvas.style.height = `${rect.height}px`;
      redraw();
    };
    resize();
    window.addEventListener("resize", resize);
    return () => window.removeEventListener("resize", resize);
  }, [visible, redraw]);

  useEffect(() => {
    redraw();
    onStrokesChange?.(strokes);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [strokes]);

  useEffect(() => {
    redraw();
    onViewportChange?.(viewport);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [viewport]);

  // Track Space key for pan-with-space-drag
  useEffect(() => {
    if (!visible) return;
    const onDown = (e: KeyboardEvent) => {
      if (e.code === "Space" && !spaceHeld.current) {
        spaceHeld.current = true;
        document.body.style.cursor = "grab";
      }
    };
    const onUp = (e: KeyboardEvent) => {
      if (e.code === "Space") {
        spaceHeld.current = false;
        document.body.style.cursor = "";
      }
    };
    window.addEventListener("keydown", onDown);
    window.addEventListener("keyup", onUp);
    return () => {
      window.removeEventListener("keydown", onDown);
      window.removeEventListener("keyup", onUp);
      document.body.style.cursor = "";
    };
  }, [visible]);

  const screenPoint = (e: React.PointerEvent<HTMLCanvasElement>): Point => {
    const canvas = canvasRef.current!;
    const rect = canvas.getBoundingClientRect();
    return { x: e.clientX - rect.left, y: e.clientY - rect.top };
  };

  const handlePointerDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const sp = screenPoint(e);
    // Middle-mouse or space-held → pan
    if (e.button === 1 || spaceHeld.current) {
      panning.current = true;
      panStart.current = { pointer: sp, viewport: { ...viewport } };
      document.body.style.cursor = "grabbing";
      e.currentTarget.setPointerCapture(e.pointerId);
      return;
    }
    if (e.button !== 0) return;
    const p = toCanvas(sp.x, sp.y);

    // Text tool: click to start text input at this position(不算 drawing)
    if (tool === "text") {
      setTextEditing({ canvasX: p.x, canvasY: p.y, value: "" });
      return;
    }

    drawing.current = true;
    e.currentTarget.setPointerCapture(e.pointerId);
    if (tool === "freehand") {
      currentStroke.current = [p];
    } else {
      shapeStart.current = p;
    }
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const sp = screenPoint(e);

    if (panning.current && panStart.current) {
      const dx = sp.x - panStart.current.pointer.x;
      const dy = sp.y - panStart.current.pointer.y;
      setViewport({
        ...panStart.current.viewport,
        x: panStart.current.viewport.x + dx,
        y: panStart.current.viewport.y + dy,
      });
      return;
    }

    if (!drawing.current) return;
    const p = toCanvas(sp.x, sp.y);

    if (tool === "freehand") {
      currentStroke.current.push(p);
      // live draw preview
      redraw();
      const canvas = canvasRef.current!;
      const ctx = canvas.getContext("2d")!;
      ctx.strokeStyle = SKETCH_COLOR;
      ctx.lineWidth = SKETCH_WIDTH / viewport.scale;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      drawStroke(ctx, {
        points: currentStroke.current,
        color: SKETCH_COLOR,
        width: SKETCH_WIDTH,
        kind: "freehand",
      });
    } else if (shapeStart.current) {
      redraw();
      const canvas = canvasRef.current!;
      const ctx = canvas.getContext("2d")!;
      ctx.strokeStyle = SKETCH_COLOR;
      ctx.lineWidth = SKETCH_WIDTH / viewport.scale;
      if (tool === "rectangle") {
        const s = shapeStart.current;
        ctx.strokeRect(s.x, s.y, p.x - s.x, p.y - s.y);
      } else if (tool === "arrow") {
        drawArrow(ctx, shapeStart.current, p, SKETCH_WIDTH / viewport.scale);
      } else if (tool === "diamond") {
        drawDiamond(ctx, shapeStart.current, p);
      }
    }
  };

  const handlePointerUp = (e: React.PointerEvent<HTMLCanvasElement>) => {
    e.currentTarget.releasePointerCapture?.(e.pointerId);

    if (panning.current) {
      panning.current = false;
      panStart.current = null;
      document.body.style.cursor = spaceHeld.current ? "grab" : "";
      return;
    }

    if (!drawing.current) return;
    drawing.current = false;
    const sp = screenPoint(e);
    const p = toCanvas(sp.x, sp.y);
    let newStroke: Stroke | null = null;

    if (tool === "freehand" && currentStroke.current.length > 1) {
      newStroke = {
        points: [...currentStroke.current],
        width: SKETCH_WIDTH,
        color: SKETCH_COLOR,
        kind: "freehand",
      };
    } else if (tool === "rectangle" && shapeStart.current) {
      newStroke = {
        points: [shapeStart.current, p],
        width: SKETCH_WIDTH,
        color: SKETCH_COLOR,
        kind: "rectangle",
      };
    } else if (tool === "arrow" && shapeStart.current) {
      newStroke = {
        points: [shapeStart.current, p],
        width: SKETCH_WIDTH,
        color: SKETCH_COLOR,
        kind: "arrow",
      };
    } else if (tool === "diamond" && shapeStart.current) {
      newStroke = {
        points: [shapeStart.current, p],
        width: SKETCH_WIDTH,
        color: SKETCH_COLOR,
        kind: "diamond",
      };
    }

    currentStroke.current = [];
    shapeStart.current = null;

    if (newStroke) {
      setStrokes((s) => {
        const next = [...s, newStroke!];
        onStrokeComplete(next.length);
        return next;
      });
    }
  };

  const handleWheel = (e: React.WheelEvent<HTMLCanvasElement>) => {
    // Mac trackpad pinch: ctrlKey == true. Wheel: normal scroll.
    // Treat both as zoom anchored at cursor for natural feel,
    // but allow plain shift-wheel for horizontal pan.
    e.preventDefault();
    const sp = screenPoint(e as unknown as React.PointerEvent<HTMLCanvasElement>);

    if (e.ctrlKey || e.metaKey) {
      // Pinch zoom or Cmd+wheel — explicit zoom
      const zoomFactor = e.deltaY < 0 ? ZOOM_STEP : 1 / ZOOM_STEP;
      zoomAt(sp, zoomFactor);
    } else if (e.shiftKey) {
      // Shift-wheel = horizontal pan
      setViewport((v) => ({ ...v, x: v.x - e.deltaY }));
    } else {
      // Normal wheel = pan (Mac trackpad two-finger scroll)
      setViewport((v) => ({ ...v, x: v.x - e.deltaX, y: v.y - e.deltaY }));
    }
  };

  const zoomAt = useCallback((screenPt: Point, factor: number) => {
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

  const zoomCenter = (factor: number) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    zoomAt({ x: rect.width / 2, y: rect.height / 2 }, factor);
  };

  const resetView = () => setViewport({ x: 0, y: 0, scale: 1 });

  const fitToContent = () => {
    if (strokes.length === 0) {
      resetView();
      return;
    }
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const s of strokes) {
      for (const p of s.points) {
        if (p.x < minX) minX = p.x;
        if (p.y < minY) minY = p.y;
        if (p.x > maxX) maxX = p.x;
        if (p.y > maxY) maxY = p.y;
      }
    }
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const padding = 40;
    const w = maxX - minX + padding * 2;
    const h = maxY - minY + padding * 2;
    const scale = Math.min(rect.width / w, rect.height / h, MAX_SCALE);
    setViewport({
      scale,
      x: rect.width / 2 - ((minX + maxX) / 2) * scale,
      y: rect.height / 2 - ((minY + maxY) / 2) * scale,
    });
  };

  const handleClear = () => setStrokes([]);
  const handleUndo = () => setStrokes((s) => s.slice(0, -1));

  const commitTextEdit = () => {
    if (!textEditing) return;
    const trimmed = textEditing.value.trim();
    if (trimmed) {
      const newStroke: Stroke = {
        points: [{ x: textEditing.canvasX, y: textEditing.canvasY }],
        width: SKETCH_WIDTH,
        color: SKETCH_COLOR,
        kind: "text",
        text: trimmed,
        fontSize: 16,
      };
      setStrokes((s) => {
        const next = [...s, newStroke];
        onStrokeComplete(next.length);
        return next;
      });
    }
    setTextEditing(null);
  };

  const cancelTextEdit = () => setTextEditing(null);

  // Auto-focus text input when it appears
  useEffect(() => {
    if (textEditing && textInputRef.current) {
      textInputRef.current.focus();
    }
  }, [textEditing]);

  if (!visible) return null;

  return (
    <div className="canvas-wrap" ref={wrapRef}>
      <div className="canvas-toolbar">
        <span className="toolbar-label">{mode === "diagram" ? "diagram" : "sketch"}</span>
        {mode === "diagram" ? (
          <>
            <button
              type="button"
              className={tool === "rectangle" ? "tool active" : "tool"}
              onClick={() => setTool("rectangle")}
            >
              ▭ 矩形
            </button>
            <button
              type="button"
              className={tool === "diamond" ? "tool active" : "tool"}
              onClick={() => setTool("diamond")}
            >
              ◆ 菱形
            </button>
            <button
              type="button"
              className={tool === "arrow" ? "tool active" : "tool"}
              onClick={() => setTool("arrow")}
            >
              → 箭頭
            </button>
            <button
              type="button"
              className={tool === "text" ? "tool active" : "tool"}
              onClick={() => setTool("text")}
            >
              T 文字
            </button>
            <button
              type="button"
              className={tool === "freehand" ? "tool active" : "tool"}
              onClick={() => setTool("freehand")}
            >
              ⌇ 自由
            </button>
          </>
        ) : (
          <span className="toolbar-hint">拖曳繪製 · 空白鍵+拖曳 / 兩指拖曳平移 · Cmd+滾輪 / 兩指捏縮放</span>
        )}
        <div className="toolbar-spacer" />
        <button type="button" className="tool" onClick={handleUndo} disabled={strokes.length === 0}>
          ↶ undo
        </button>
        <button type="button" className="tool" onClick={handleClear} disabled={strokes.length === 0}>
          ✕ clear
        </button>
        <span className="toolbar-divider" />
        <button type="button" className="tool" onClick={() => zoomCenter(1 / ZOOM_STEP)} title="縮小">
          −
        </button>
        <span className="toolbar-zoom">{Math.round(viewport.scale * 100)}%</span>
        <button type="button" className="tool" onClick={() => zoomCenter(ZOOM_STEP)} title="放大">
          ＋
        </button>
        <button type="button" className="tool" onClick={fitToContent} title="符合內容">
          ⤢ fit
        </button>
        <button type="button" className="tool" onClick={resetView} title="重設視圖">
          ⟲ reset
        </button>
        <span className="toolbar-count">{strokes.length} strokes</span>
      </div>
      <canvas
        ref={canvasRef}
        className="sketch-canvas"
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerLeave={handlePointerUp}
        onWheel={handleWheel}
        style={{ cursor: tool === "text" ? "text" : undefined }}
      />
      {textEditing && (
        <input
          ref={textInputRef}
          className="canvas-text-input"
          value={textEditing.value}
          onChange={(e) => {
            // 用 browser-driven isComposing,IME 組字中跳過 DOM override
            if ((e.nativeEvent as InputEvent).isComposing) return;
            setTextEditing({ ...textEditing, value: e.target.value });
          }}
          onCompositionEnd={(e) => {
            setTextEditing({ ...textEditing, value: e.currentTarget.value });
          }}
          onKeyDown={(e) => {
            // IME 組字中按 Enter 是選字,不要 commit
            if ((e.nativeEvent as KeyboardEvent).isComposing) return;
            if (e.key === "Enter") {
              e.preventDefault();
              commitTextEdit();
            } else if (e.key === "Escape") {
              e.preventDefault();
              cancelTextEdit();
            }
          }}
          onBlur={commitTextEdit}
          placeholder="輸入文字後按 Enter (Esc 取消)"
          style={{
            position: "absolute",
            // Convert canvas coord to screen coord
            left: textEditing.canvasX * viewport.scale + viewport.x,
            top: textEditing.canvasY * viewport.scale + viewport.y,
            fontSize: `${16 * viewport.scale}px`,
            minWidth: `${120 * viewport.scale}px`,
          }}
        />
      )}
    </div>
  );
}

function drawStroke(ctx: CanvasRenderingContext2D, s: Stroke) {
  const kind = s.kind ?? "freehand";

  // Text stroke needs only 1 point
  if (kind === "text") {
    if (s.points.length < 1 || !s.text) return;
    const fontSize = s.fontSize ?? 16;
    ctx.fillStyle = s.color;
    ctx.font = `${fontSize}px "Noto Sans TC", "Source Han Sans TC", sans-serif`;
    ctx.textBaseline = "top";
    const pt = s.points[0];
    // Multi-line support
    const lines = s.text.split("\n");
    lines.forEach((line, i) => {
      ctx.fillText(line, pt.x, pt.y + i * fontSize * 1.4);
    });
    return;
  }

  if (s.points.length < 2) return;
  ctx.strokeStyle = s.color;

  if (kind === "freehand") {
    ctx.beginPath();
    ctx.moveTo(s.points[0].x, s.points[0].y);
    for (let i = 1; i < s.points.length; i++) {
      ctx.lineTo(s.points[i].x, s.points[i].y);
    }
    ctx.stroke();
  } else if (kind === "rectangle") {
    const a = s.points[0];
    const b = s.points[1];
    ctx.strokeRect(a.x, a.y, b.x - a.x, b.y - a.y);
  } else if (kind === "arrow") {
    drawArrow(ctx, s.points[0], s.points[1], ctx.lineWidth);
  } else if (kind === "diamond") {
    drawDiamond(ctx, s.points[0], s.points[1]);
  }
}

function drawDiamond(ctx: CanvasRenderingContext2D, from: Point, to: Point) {
  // Diamond inscribed in bounding box (from → to)
  const cx = (from.x + to.x) / 2;
  const cy = (from.y + to.y) / 2;
  const halfW = Math.abs(to.x - from.x) / 2;
  const halfH = Math.abs(to.y - from.y) / 2;
  ctx.beginPath();
  ctx.moveTo(cx, cy - halfH);  // top
  ctx.lineTo(cx + halfW, cy);  // right
  ctx.lineTo(cx, cy + halfH);  // bottom
  ctx.lineTo(cx - halfW, cy);  // left
  ctx.closePath();
  ctx.stroke();
}

function drawArrow(ctx: CanvasRenderingContext2D, from: Point, to: Point, lineWidth: number) {
  const headLen = Math.max(10, lineWidth * 5);
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const angle = Math.atan2(dy, dx);
  ctx.beginPath();
  ctx.moveTo(from.x, from.y);
  ctx.lineTo(to.x, to.y);
  ctx.lineTo(
    to.x - headLen * Math.cos(angle - Math.PI / 6),
    to.y - headLen * Math.sin(angle - Math.PI / 6)
  );
  ctx.moveTo(to.x, to.y);
  ctx.lineTo(
    to.x - headLen * Math.cos(angle + Math.PI / 6),
    to.y - headLen * Math.sin(angle + Math.PI / 6)
  );
  ctx.stroke();
}

// Editorial-style faint dot grid for spatial anchoring.
function drawDotGrid(
  ctx: CanvasRenderingContext2D,
  viewportWidth: number,
  viewportHeight: number,
  viewport: Viewport
) {
  if (viewport.scale < 0.4) return; // too zoomed-out — skip grid
  const spacing = 32; // canvas units between dots
  ctx.save();
  ctx.fillStyle = "#d8d2c8";
  // Visible canvas-coord bounds
  const x0 = -viewport.x / viewport.scale;
  const y0 = -viewport.y / viewport.scale;
  const x1 = (viewportWidth - viewport.x) / viewport.scale;
  const y1 = (viewportHeight - viewport.y) / viewport.scale;
  const startX = Math.floor(x0 / spacing) * spacing;
  const startY = Math.floor(y0 / spacing) * spacing;
  const r = 0.8 / viewport.scale;
  for (let x = startX; x < x1; x += spacing) {
    for (let y = startY; y < y1; y += spacing) {
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();
}
