"""FastAPI server:走查 web UI 後端。

Endpoints:
- GET /             → 前端 SPA(從 frontend/dist 提供)
- WS  /ws           → 走查 session(雙向訊息)
- WS  /ws/interview → 訪談 session(雙向訊息)
- GET /api/config   → 取得 run_id / persona / condition(server 啟動時 set)
"""
import asyncio
import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from harness.llm_interviewer import LLMInterviewer
from harness.web.walkthrough_session import WalkthroughSession


# Server-wide config (set by entry script before uvicorn.run)
class ServerConfig:
    run_id: str = ""
    persona: str = "P01"
    condition: str = "baseline"
    run_dir: Path = Path()
    config_dir: Path = Path()
    frontend_dist: Path = Path()
    puzzle_vars_file: str = "puzzle_vars_default.yaml"  # "_TEST" for fast smoke
    test_mode: bool = False
    last_session_snapshot: Optional[dict] = None


config = ServerConfig()
app = FastAPI(title="Walkthrough Protocol UI")


@app.get("/api/config")
async def get_config():
    return JSONResponse({
        "run_id": config.run_id,
        "persona": config.persona,
        "condition": config.condition,
        "test_mode": config.test_mode,
    })


# ───────────── Walkthrough WebSocket ─────────────

@app.websocket("/ws")
async def walkthrough_ws(websocket: WebSocket):
    await websocket.accept()
    loop = asyncio.get_running_loop()

    state_queue: asyncio.Queue = asyncio.Queue()

    def state_change_cb(snapshot: dict):
        # Called from any thread; schedule send via queue
        loop.call_soon_threadsafe(
            state_queue.put_nowait,
            {"type": "state", "snapshot": snapshot}
        )

    def intervention_cb(intervention: dict):
        loop.call_soon_threadsafe(
            state_queue.put_nowait,
            {"type": "intervention", **intervention}
        )

    session = WalkthroughSession(
        run_id=config.run_id,
        persona=config.persona,
        condition=config.condition,
        run_dir=config.run_dir,
        config_dir=config.config_dir,
        intervention_callback=intervention_cb,
        state_change_callback=state_change_cb,
        puzzle_vars_file=config.puzzle_vars_file,
        test_mode=config.test_mode,
    )

    # Initial state push
    await websocket.send_json({"type": "state", "snapshot": session.snapshot_state()})

    # Background tick(production: 30s / test: 3s,讀 puzzle_vars)
    review_interval = float(session.puzzle_vars.get("server_review_interval_seconds", 30))
    review_stop = asyncio.Event()

    async def review_loop():
        while not review_stop.is_set():
            try:
                await asyncio.wait_for(review_stop.wait(), timeout=review_interval)
            except asyncio.TimeoutError:
                session.process_window_review_tick()

    # Background pusher (drain state_queue → websocket)
    async def pusher():
        while not review_stop.is_set():
            try:
                msg = await asyncio.wait_for(state_queue.get(), timeout=0.5)
                await websocket.send_json(msg)
            except asyncio.TimeoutError:
                continue
            except Exception:
                break

    review_task = asyncio.create_task(review_loop())
    push_task = asyncio.create_task(pusher())

    try:
        while True:
            msg = await websocket.receive_json()
            event_type = msg.get("type")

            if event_type == "keystroke":
                session.process_keystroke(msg["char"], msg["timestamp_ms"])
            elif event_type == "modality_switch":
                session.process_modality_switch(msg["to"], msg["timestamp_ms"])
            elif event_type == "reference_open":
                session.process_reference_open(msg["ref_type"], msg["timestamp_ms"])
            elif event_type == "phase_transition":
                session.process_phase_transition(msg["timestamp_ms"])
            elif event_type == "stroke":
                session.process_stroke(
                    modality=msg.get("modality", session.current_modality),
                    stroke_count=msg.get("stroke_count", 1),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "backspace":
                session.process_backspace(
                    count=msg.get("count", 1),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "undo":
                session.process_undo(ts=msg["timestamp_ms"])
            elif event_type == "viewport_change":
                session.process_viewport_change(
                    modality=msg.get("modality", session.current_modality),
                    viewport=msg.get("viewport", {}),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "note_create":
                session.process_note_create(
                    note_id=msg["note_id"], x=msg.get("x", 0), y=msg.get("y", 0),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "note_text":
                session.process_note_text(
                    note_id=msg["note_id"], text=msg.get("text", ""),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "note_move":
                session.process_note_move(
                    note_id=msg["note_id"], x=msg.get("x", 0), y=msg.get("y", 0),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "note_delete":
                session.process_note_delete(
                    note_id=msg["note_id"], text_length=msg.get("text_length", 0),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "note_select":
                session.process_note_select(
                    note_id=msg["note_id"], selected=msg.get("selected", False),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "note_justify":
                session.process_note_justify(
                    note_id=msg["note_id"], text=msg.get("text", ""),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "intervention_response":
                session.process_intervention_response(
                    intervention_id=msg["intervention_id"],
                    response=msg.get("response", "ignore"),
                    ts=msg["timestamp_ms"],
                )
            elif event_type == "end_run":
                session.end_run()
                config.last_session_snapshot = session.end_snapshot()
                await websocket.send_json({"type": "end_acknowledged"})
                break
            elif event_type == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        pass
    finally:
        review_stop.set()
        review_task.cancel()
        push_task.cancel()
        if not session.ended:
            session.end_run()
            config.last_session_snapshot = session.end_snapshot()


# ───────────── Interview WebSocket ─────────────

@app.websocket("/ws/interview")
async def interview_ws(websocket: WebSocket):
    await websocket.accept()
    interviewer = LLMInterviewer(
        config_dir=config.config_dir,
        audit_path=config.run_dir / "llm_interviewer_audit.jsonl",
        condition=config.condition,
        session_snapshot=config.last_session_snapshot,
    )

    # 第一題
    q = interviewer.get_next_question()
    await websocket.send_json({"type": "question", **q})

    try:
        while q and q.get("action") != "結束":
            msg = await websocket.receive_json()
            if msg.get("type") != "answer":
                continue
            answer = msg.get("text", "")
            # call LLM (sync) → push next
            q = interviewer.record_answer_and_decide(answer)
            if q:
                await websocket.send_json({"type": "question", **q})
        # 結束訊號
        await websocket.send_json({"type": "interview_done"})
    except WebSocketDisconnect:
        pass


# ───────────── Static files (must be last) ─────────────

@app.get("/")
async def serve_index():
    index_path = config.frontend_dist / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return JSONResponse(
        {"error": "frontend not built. Run: cd frontend && npm install && npm run build"},
        status_code=503,
    )


# Mount static assets at /assets (Vite default)
def mount_static():
    """Called after config is set."""
    assets_dir = config.frontend_dist / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
