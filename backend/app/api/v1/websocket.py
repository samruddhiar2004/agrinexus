import json
import logging
from typing import Dict, List, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger("agrinexus.websocket")

router = APIRouter(tags=["Real-Time WebSockets"])


class ConnectionManager:
    """Manages active browser WebSocket subscriptions for zero-latency telemetry streaming."""

    def __init__(self):
        # greenhouse_id -> list of active websockets
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, greenhouse_id: str, websocket: WebSocket):
        await websocket.accept()
        if greenhouse_id not in self.active_connections:
            self.active_connections[greenhouse_id] = []
        self.active_connections[greenhouse_id].append(websocket)
        logger.info(f"WebSocket client connected to greenhouse stream: {greenhouse_id}")

    def disconnect(self, greenhouse_id: str, websocket: WebSocket):
        if greenhouse_id in self.active_connections:
            if websocket in self.active_connections[greenhouse_id]:
                self.active_connections[greenhouse_id].remove(websocket)
                logger.info(f"WebSocket client disconnected from: {greenhouse_id}")

    async def broadcast(self, greenhouse_id: str, message: Dict[str, Any]):
        if greenhouse_id in self.active_connections:
            dead_connections = []
            for connection in self.active_connections[greenhouse_id]:
                try:
                    await connection.send_text(json.dumps(message))
                except Exception:
                    dead_connections.append(connection)
            for dead in dead_connections:
                self.active_connections[greenhouse_id].remove(dead)


ws_manager = ConnectionManager()


@router.websocket("/ws/{greenhouse_id}")
async def websocket_telemetry_endpoint(websocket: WebSocket, greenhouse_id: str):
    """
    Subscribes client to live microclimate telemetry streaming for a specified greenhouse.
    Broadcasts readings as soon as they are ingested from IoT Hub or simulator.
    """
    await ws_manager.connect(greenhouse_id, websocket)
    try:
        # Send initial confirmation packet
        await websocket.send_text(json.dumps({
            "type": "CONNECTION_ESTABLISHED",
            "greenhouse_id": greenhouse_id,
            "message": "Live AgriNexus streaming channel active."
        }))
        while True:
            # Keep connection alive; accept any ping/pong
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
    except WebSocketDisconnect:
        ws_manager.disconnect(greenhouse_id, websocket)
    except Exception as e:
        logger.warning(f"WebSocket error on {greenhouse_id}: {e}")
        ws_manager.disconnect(greenhouse_id, websocket)
