from sqlalchemy import Column, Integer, String, DateTime, JSON, func
from sqlalchemy.orm import relationship
from .db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    nickname = Column(String(64), unique=True, nullable=False)
    # store hashed passwords if implementing full auth; for nickname-only, we allow ephemeral
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Leaderboard(Base):
    __tablename__ = "leaderboard"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    wins = Column(Integer, default=0)
    losses = Column(Integer, default=0)
    draws = Column(Integer, default=0)
    score = Column(Integer, default=0)  # custom scoring logic

class GameRecord(Base):
    __tablename__ = "games"
    id = Column(Integer, primary_key=True, index=True)
    player_x = Column(Integer, nullable=False)
    player_o = Column(Integer, nullable=False)
    moves = Column(JSON, default=[])  # store list of moves (pos, symbol, timestamp)
    result = Column(String(16), nullable=True)  # 'X', 'O', 'draw'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
