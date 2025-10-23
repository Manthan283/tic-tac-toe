# CoT: FastAPI app composition; mounts routers and WebSocket endpoint. Use Redis for matchmaking.
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, Query
from .routers import auth_router, leaderboard_router, health
from .db import get_db, engine, Base
from .config import settings
from .auth import decode_token
from redis.asyncio import Redis
from .matchmaking import enqueue, dequeue_pair, create_room, MATCH_QUEUE_KEY
from .ws_manager import connect, disconnect, handle_message, teardown_room, broadcast, ROOMS
from .db import AsyncSessionLocal
import asyncio

app = FastAPI(title="TicTacToe Server")

# register routers
app.include_router(auth_router.router)
app.include_router(leaderboard_router.router)
app.include_router(health.router)

# Redis client (global)
redis = Redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)

@app.on_event("startup")
async def startup():
    # create tables if not exists (for local dev only)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, token: str = Query(...)):
    # token param holds JWT (for demo). Decode and validate.
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=4001)
        return
    user_id = payload["user_id"]
    # symbol mapping: decide X for whoever is player_x in room stored in redis or in ROOMS.
    # For simplicity: if room exists in ROOMS, check players; else assume connecting client is in server-side room.
    # Here we assume room_id pre-created by matchmaking and contains X/O assignment.
    # Accept connection and register
    # symbol selection: if in room data
    # Attempt to find redis room to map user to symbol
    room_data_raw = await redis.get("room:" + room_id)
    symbol = None
    if room_data_raw:
        room_data = json.loads(room_data_raw)
        if room_data.get("player_x") and int(room_data["player_x"]["user_id"]) == user_id:
            symbol = "X"
        elif room_data.get("player_o") and int(room_data["player_o"]["user_id"]) == user_id:
            symbol = "O"
    if not symbol:
        # fallback: if ROOMS has a slot we fill it (use X/O based on vacancy)
        room = ROOMS.get(room_id)
        if room:
            # pick opposite of existing
            existing_symbols = set(room["players"].values())
            symbol = "O" if "X" in existing_symbols else "X"
        else:
            symbol = "X"
    try:
        await connect(websocket, room_id, user_id, symbol)
        while True:
            data = await websocket.receive_json()
            await handle_message(room_id, user_id, data)
    except WebSocketDisconnect:
        await disconnect(room_id, user_id)
    except Exception:
        await disconnect(room_id, user_id)
