import json
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import STATIC_DIR
from app.state import state
from app.websocket_manager import WebSocketManager
from app.collector.investing_scraper import watch_quotes
from app.storage.repository import init_db

manager = WebSocketManager()

def log_task_result(task: asyncio.Task):
    try:
        exc = task.exception()
        if exc:
            print(f"[TASK] watch_quotes finalizou com erro: {exc}")
    except asyncio.CancelledError:
        print("[TASK] watch_quotes cancelada")
    except Exception as e:
        print(f"[TASK] erro ao inspecionar task: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    task = asyncio.create_task(watch_quotes(manager, state, None))
    task.add_done_callback(log_task_result)
    app.state.watch_task = task

    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            print("[TASK] encerrada no shutdown")

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/")
async def home():
    return FileResponse(STATIC_DIR / "index.html")

@app.get("/macro")
async def macro():
    return FileResponse(STATIC_DIR / "macro.html")

@app.get("/api/latest")
async def api_latest():
    return state["latest_snapshot"]

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        await websocket.send_text(json.dumps({
            "type": "macro_snapshot",
            "quotes": state["latest_quotes"],
            "snapshot": state["latest_snapshot"]
        }, ensure_ascii=False))

        while True:
            await websocket.receive_text()
    except Exception:
        manager.disconnect(websocket)