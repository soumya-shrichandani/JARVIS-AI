"""
JARVIS - Remote Web & Mobile Cyber Dashboard
FastAPI and WebSocket server enabling wireless smartphone command and real-time telemetry streaming.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import socket
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Set

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from actions.system_telemetry import get_telemetry_snapshot
from config import load_config
from core.engine import GLOBAL_ENGINE

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="JARVIS Mobile Command Bridge")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


class ConnectionManager:
    """Manages real-time WebSocket client subscriptions."""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        data_text = json.dumps(message)
        dead = []
        for connection in list(self.active_connections):
            try:
                await connection.send_text(data_text)
            except Exception:
                dead.append(connection)
        for d in dead:
            self.active_connections.discard(d)


MANAGER = ConnectionManager()


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


@app.get("/api/telemetry")
async def get_telemetry():
    """Returns live hardware metrics to mobile clients."""
    return get_telemetry_snapshot()


@app.post("/api/command")
async def post_command(payload: Dict[str, str]):
    """Receives mobile command and dispatches to Jarvis core engine."""
    cmd = payload.get("command", "").strip()
    if not cmd:
        raise HTTPException(status_code=400, detail="Command string is empty")

    GLOBAL_ENGINE.process_command(cmd, source="mobile_dashboard")
    return {"status": "dispatched", "command": cmd}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Real-time bi-directional telemetry and speech streaming channel."""
    await MANAGER.connect(websocket)
    try:
        # Send initial status
        await websocket.send_text(json.dumps({
            "type": "system",
            "message": "Connected to JARVIS Mobile Bridge (By Soumya shrichandani)"
        }))
        while True:
            data = await websocket.receive_text()
            try:
                parsed = json.loads(data)
                if parsed.get("type") == "command":
                    GLOBAL_ENGINE.process_command(parsed.get("text", ""), source="mobile_ws")
            except Exception:
                pass
    except WebSocketDisconnect:
        MANAGER.disconnect(websocket)


# Mount static cyber web application files
if STATIC_DIR.exists():
    app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")


def get_local_ip() -> str:
    """Detects LAN IP for QR code and phone connections."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def start_dashboard_server(host: str = "0.0.0.0", port: int = 8080) -> threading.Thread:
    """Launches FastAPI uvicorn daemon in a dedicated background thread."""
    import uvicorn

    def _run():
        uvicorn.run(app, host=host, port=port, log_level="warning")

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread
