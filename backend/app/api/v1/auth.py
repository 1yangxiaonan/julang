"""认证 API。"""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import create_access_token, get_current_user_id
from app.models import User
from passlib.context import CryptContext

router = APIRouter(prefix="/auth", tags=["auth"])
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


class RegisterIn(BaseModel):
    nickname: str = Field(..., min_length=1, max_length=64)
    email: str = Field(..., max_length=128)
    phone: str = Field(..., min_length=6, max_length=20)
    password: str = Field(..., min_length=6, max_length=128)


class LoginIn(BaseModel):
    account: str = Field(..., description="邮箱或手机号")
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    nickname: str
    phone: str
    email: str
    avatar: str | None = None
    role: str
    status: str
    created_at: str

    class Config:
        from_attributes = True


@router.post("/register", response_model=dict)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    if db.execute(select(User).where(User.email == body.email)).scalar_one_or_none():
        raise HTTPException(400, "邮箱已注册")
    if db.execute(select(User).where(User.phone == body.phone)).scalar_one_or_none():
        raise HTTPException(400, "手机号已注册")
    u = User(
        nickname=body.nickname,
        email=body.email,
        phone=body.phone,
        password_hash=pwd_ctx.hash(body.password),
    )
    db.add(u)
    db.commit()
    return {"code": 0, "message": "注册成功"}


@router.post("/login", response_model=dict)
def login(body: LoginIn, db: Session = Depends(get_db)):
    u = db.execute(
        select(User).where((User.email == body.account) | (User.phone == body.account))
    ).scalar_one_or_none()
    if u is None or not pwd_ctx.verify(body.password, u.password_hash):
        raise HTTPException(400, "账号或密码错误")
    # 封禁过期自动恢复（允许登录，写操作由 deps 层拦截）
    if u.status == "banned" and u.banned_until:
        now = datetime.now(timezone.utc)
        ban_end = u.banned_until.replace(tzinfo=timezone.utc)
        if ban_end <= now:
            u.status = "active"
            u.banned_until = None
            u.ban_reason = None
            u.warn_count = 0
            db.commit()
    token = create_access_token(u.id)
    return {"code": 0, "data": TokenOut(access_token=token).model_dump()}


@router.get("/users/{user_id}")
def get_public_user(user_id: int, db: Session = Depends(get_db)):
    """公开用户主页 — 不返回手机号/邮箱等敏感信息"""
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "用户不存在")
    # 统计
    from app.models import Comment, Favorite, WatchingHistory
    comments_count = db.execute(
        select(func.count(Comment.id)).where(Comment.user_id == user_id)
    ).scalar() or 0
    favorites_count = db.execute(
        select(func.count(Favorite.id)).where(Favorite.user_id == user_id)
    ).scalar() or 0
    watching_count = db.execute(
        select(func.count(WatchingHistory.id)).where(WatchingHistory.user_id == user_id)
    ).scalar() or 0
    return {
        "code": 0,
        "data": {
            "id": u.id, "nickname": u.nickname, "avatar": u.avatar,
            "role": u.role, "status": u.status,
            "created_at": u.created_at.isoformat() if u.created_at else None,
            "comments_count": comments_count,
            "favorites_count": favorites_count,
            "watching_count": watching_count,
        },
    }


@router.get("/me", response_model=dict)
def me(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    u = db.get(User, user_id)
    return {
        "code": 0,
        "data": {
            "id": u.id, "nickname": u.nickname, "phone": u.phone, "email": u.email,
            "avatar": u.avatar, "role": u.role, "status": u.status,
            "warn_count": u.warn_count, "banned_until": u.banned_until.isoformat() if u.banned_until else None,
        },
    }
