import uuid
import json
from typing import Optional
from redis.asyncio import Redis
from .config import settings

MATCH_QUEUE_KEY = "matchmaking_queue"  # list of user tokens or ids
ROOM_PREFIX = "room:"  # will store per-room metadata in Redis JSON

async def enqueue(redis: Redis, user_id: int, nickname: str) -> str:
    # User enters queue; return queue position or reserved token
    token = str(uuid.uuid4())
    payload = json.dumps({"token": token, "user_id": user_id, "nickname": nickname})
    await redis.lpush(MATCH_QUEUE_KEY, payload)
    return token

async def dequeue_pair(redis: Redis) -> Optional[dict]:
    # Try to pop two players atomically using RPOPLPUSH pattern or via Lua script.
    # Simpler approach: use BRPOP with count==2 would block; here we try to pop two immediately.
    first = await redis.rpop(MATCH_QUEUE_KEY)
    if not first:
        return None
    second = await redis.rpop(MATCH_QUEUE_KEY)
    if not second:
        # put back the first
        await redis.rpush(MATCH_QUEUE_KEY, first)
        return None
    p1 = json.loads(first)
    p2 = json.loads(second)
    # create room metadata
    room_id = str(uuid.uuid4())
    room_data = {"room_id": room_id, "player_x": p1, "player_o": p2}
    await redis.set(ROOM_PREFIX + room_id, json.dumps(room_data))
    return room_data

async def create_room(redis: Redis, player_creator: dict) -> dict:
    room_id = str(uuid.uuid4())
    room_data = {"room_id": room_id, "player_x": player_creator, "player_o": None}
    await redis.set(ROOM_PREFIX + room_id, json.dumps(room_data))
    return room_data
