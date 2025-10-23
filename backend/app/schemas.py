from pydantic import BaseModel
from typing import List, Optional, Dict

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserCreate(BaseModel):
    nickname: str

class UserOut(BaseModel):
    id: int
    nickname: str

    class Config:
        orm_mode = True

class LeaderboardEntry(BaseModel):
    user_id: int
    wins: int
    losses: int
    draws: int
    score: int

class Move(BaseModel):
    position: int  # 0..8
    symbol: str    # 'X' or 'O'
