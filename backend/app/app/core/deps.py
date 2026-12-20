from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import get_db
from app.models import User

_ALG = "HS256"
_WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def create_access_token(user_id: int) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(hours=settings.JWT_EXPIRE_HOURS)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=_ALG)


def _extract_user_id(request: Request) -> Optional[int]:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth[7:]
    try:
        payload = jwt.decode(token, get_settings().JWT_SECRET, algorithms=[_ALG])
        sub = payload.get("sub")
        return int(sub) if sub else None
    except (jwt.InvalidTokenError, ValueError):
        return None


def get_current_user_id(
    request: Request,
    db: Session = Depends(get_db),
) -> int:
    uid = _extract_user_id(request)
    if uid is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="未登录或登录已过期")
    user = db.get(User, uid)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="用户不存在")

    # 封禁检查 — 只拦截写操作，GET 请求放行（让被封用户能查看状态）
    if user.status == "banned":
        now = datetime.now(timezone.utc)
        if user.banned_until and user.banned_until.replace(tzinfo=timezone.utc) > now:
            if request.method in _WRITE_METHODS:
                remain = user.banned_until.replace(tzinfo=timezone.utc) - now
                hours = int(remain.total_seconds() // 3600)
                minutes = int((remain.total_seconds() % 3600) // 60)
                raise HTTPException(
                    status.HTTP_403_FORBIDDEN,
                    detail=f"账号已被封禁，剩余 {hours}小时{minutes}分钟",
                )
            # GET 请求 — 放行，让前端能看到封禁状态
        else:
            # 封禁过期，自动恢复
            user.status = "active"
            user.banned_until = None
            user.ban_reason = None
            user.warn_count = 0
            db.commit()
    return uid


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    uid = get_current_user_id(request, db)
    return db.get(User, uid)


def get_current_admin(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    admin = get_current_user(request, db)
    if admin.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="需要管理员权限")
    return admin
