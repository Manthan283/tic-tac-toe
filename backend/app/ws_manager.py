# CoT: WebSocket manager for per-room server-authoritative sessions.
# It handles connections, message routing, and authoritative move validation.
from fastapi import WebSocket
from typing import Dict, Any
import asyncio
import json
from .game_logic import initial_board, apply_move
from redis.asyncio import Redis
from .config import settings

# In-memory maps: room_id -> {connections, board, turn, players}
# Note: In production you'd persist active sessions and use Redis pub/sub to scale across processes.
ROOMS: Dict[str, Dict[str, Any]] = {}

async def connect(ws: WebSocket, room_id: str, user_id: int, symbol: str):
    await ws.accept()
    room = ROOMS.setdefault(room_id, {"connections": {}, "board": initial_board(), "turn": "X", "players": {}})
    room["connections"][user_id] = ws
    room["players"][user_id] = symbol
    # send initial state to this client
    await ws.send_json({"type": "state", "board": room["board"], "turn": room["turn"], "you": symbol})

async def disconnect(room_id: str, user_id: int):
    room = ROOMS.get(room_id)
    if not room:
        return
    room["connections"].pop(user_id, None)
    # if no players left, delete room after timeout
    if not room["connections"]:
        await asyncio.sleep(60)
        if not room["connections"]:
            ROOMS.pop(room_id, None)

async def handle_message(room_id: str, user_id: int, message: dict):
    room = ROOMS.get(room_id)
    if not room:
        return
    # validate move messages only
    if message.get("type") == "move":
        pos = int(message.get("position"))
        symbol = room["players"].get(user_id)
        if not symbol:
            # unknown player
            await send_to_user(room, user_id, {"type":"error","msg":"not a player in this room"})
            return
        # check turn
        if room["turn"] != symbol:
            await send_to_user(room, user_id, {"type":"error","msg":"not your turn"})
            return
        try:
            new_board, outcome = apply_move(room["board"], pos, symbol)
        except Exception as e:
            await send_to_user(room, user_id, {"type":"error","msg": str(e)})
            return
        room["board"] = new_board
        # toggle turn
        room["turn"] = "O" if room["turn"] == "X" else "X"
        # broadcast updated state
        await broadcast(room_id, {"type":"state","board":room["board"],"turn":room["turn"]})
        if outcome:
            # game ended; announce
            await broadcast(room_id, {"type":"result","result": outcome})
            # optionally persist GameRecord and update leaderboard (handled in route via event)
            # teardown room after short delay
            await asyncio.sleep(2)
            await teardown_room(room_id)

async def send_to_user(room: dict, user_id: int, payload: dict):
    ws = room["connections"].get(user_id)
    if ws:
        await ws.send_json(payload)

async def broadcast(room_id: str, payload: dict):
    room = ROOMS.get(room_id)
    if not room:
        return
    tasks = []
    for ws in room["connections"].values():
        tasks.append(ws.send_json(payload))
    await asyncio.gather(*tasks, return_exceptions=True)

async def teardown_room(room_id: str):
    room = ROOMS.pop(room_id, None)
    # close connections gracefully
    if not room:
        return
    for ws in room["connections"].values():
        try:
            await ws.close()
        except:
            pass
