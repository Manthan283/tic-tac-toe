# CoT: Simple nickname-based sign-in. Create user if not exists and return JWT token.
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from ..db import get_db
from ..models import User
from ..schemas import UserCreate, Token, UserOut
from ..auth import create_access_token
from datetime import timedelta
from ..config import settings

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", response_model=Token)
async def signup(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    # Create or return existing user by nickname
    nickname = payload.nickname.strip()
    if not nickname:
        raise HTTPException(400, "nickname required")
    q = await db.execute(select(User).where(User.nickname == nickname))
    existing = q.scalars().first()
    if existing:
        user = existing
    else:
        user = User(nickname=nickname)
        db.add(user)
        try:
            await db.commit()
            await db.refresh(user)
        except IntegrityError:
            await db.rollback()
            q = await db.execute(select(User).where(User.nickname == nickname))
            user = q.scalars().first()
    access_token = create_access_token({"user_id": user.id, "nickname": user.nickname})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserOut)
async def me(token: str):
    # For brevity: expect token passed as query param in simple demo; production use Authorization header
    from ..auth import decode_token
    payload = decode_token(token)
    if not payload:
        raise HTTPException(401, "invalid token")
    return {"id": payload["user_id"], "nickname": payload["nickname"]}
