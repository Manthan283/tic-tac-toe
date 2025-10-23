# CoT: leaderboard REST endpoints (read heavy)
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..db import get_db
from ..models import Leaderboard, User
from ..schemas import LeaderboardEntry

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])

@router.get("/", response_model=List[LeaderboardEntry])
async def get_leaderboard(limit: int = 50, db: AsyncSession = Depends(get_db)):
    q = await db.execute(select(Leaderboard).order_by(Leaderboard.score.desc()).limit(limit))
    rows = q.scalars().all()
    return rows
