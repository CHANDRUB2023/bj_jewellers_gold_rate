import asyncio
from datetime import datetime, timezone
from decimal import Decimal
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.logging import logger
from app.db.session import SessionLocal
from app.services.market_service import MarketService

router = APIRouter(tags=["WebSocket"])
market_service = MarketService()

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"[WS] Client connected. Active clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"[WS] Client disconnected. Active clients: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)

    async def broadcast_market_update(self, quote_dict: dict):
        payload = {
            "event": "price_update",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **quote_dict,
        }
        await self.broadcast(payload)

manager = ConnectionManager()

def get_market_snapshot() -> dict:
    db = SessionLocal()
    try:
        gold_spot = market_service.get_latest_price(db, "XAU/USD")
        silver_spot = market_service.get_latest_price(db, "XAG/USD")
        gold_24k = market_service.get_latest_price(db, "GOLD_24K_INR")
        gold_22k = market_service.get_latest_price(db, "GOLD_22K_INR")

        return {
            "gold_spot_usd": float(gold_spot.price) if gold_spot else None,
            "silver_spot_usd": float(silver_spot.price) if silver_spot else None,
            "gold_24k_10g_inr": float(gold_24k.price) if gold_24k else None,
            "gold_22k_10g_inr": float(gold_22k.price) if gold_22k else None,
            "source": gold_spot.provider if gold_spot else "BJ Jewellers Market System",
            "source_timestamp": gold_spot.source_timestamp.isoformat() if gold_spot else None,
        }
    finally:
        db.close()

@router.websocket("/ws/markets")
async def websocket_markets_stream(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send initial snapshot immediately upon connection
        snapshot = get_market_snapshot()
        await websocket.send_json({
            "event": "snapshot",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **snapshot,
        })

        # Keep alive loop: sends heartbeat every 20 seconds, or processes incoming client pings
        while True:
            try:
                # Wait for client message with a 20-second timeout
                client_msg = await asyncio.wait_for(websocket.receive_text(), timeout=20.0)
                if client_msg.strip().lower() in ("ping", '{"event":"ping"}'):
                    await websocket.send_json({"event": "pong", "server_time": datetime.now(timezone.utc).isoformat()})
            except asyncio.TimeoutError:
                # Send server heartbeat to maintain TCP keep-alive
                await websocket.send_json({
                    "event": "heartbeat",
                    "server_time": datetime.now(timezone.utc).isoformat(),
                })
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.warning(f"[WS] Client error: {e}")
        manager.disconnect(websocket)
