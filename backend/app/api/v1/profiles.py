"""用户个人中心 & 观看历史 API。"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import WatchingHistory, Drama, Episode, Comment, User

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("/watching/by-user/{user_id}")
def list_public_watching(
    user_id: int,
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """公开：某用户追剧中的剧集"""
    rows = db.execute(
        select(WatchingHistory).where(WatchingHistory.user_id == user_id).order_by(
            WatchingHistory.watched_at.desc()
        ).limit(limit)
    ).scalars().all()
    dramas = []
    for w in rows:
        d = db.get(Drama, w.drama_id)
        if d:
            dramas.append({
                "id": d.id, "title": d.title, "cover_url": d.cover_url,
                "category": d.category, "episodes_count": d.episodes_count,
                "episode_number": w.episode_number,
            })
    return {"code": 0, "data": dramas}


@router.get("/me")
def get_my_profile(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """我的信息（含统计）。"""
    fav_count = db.execute(
        select(Comment).where(Comment.user_id == user.id, Comment.moderation_status == "approved")
    ).scalars().first()  # 只用来触发 query builder
    fav_count = db.execute(
        select(Comment).where(Comment.user_id == user.id, Comment.moderation_status == "approved")
    ).all()  # placeholder

    from sqlalchemy import func
    comment_count = db.execute(
        select(func.count(Comment.id)).where(
            Comment.user_id == user.id, Comment.moderation_status == "approved"
        )
    ).scalar_one()
    history_count = db.execute(
        select(func.count(WatchingHistory.id)).where(WatchingHistory.user_id == user.id)
    ).scalar_one()
    return {
        "code": 0,
        "data": {
            "id": user.id,
            "nickname": user.nickname,
            "phone": user.phone[:3] + "****" + user.phone[-4:] if len(user.phone) >= 7 else user.phone,
            "avatar": user.avatar,
            "status": user.status,
            "banned_until": user.banned_until.isoformat() if user.banned_until else None,
            "ban_reason": user.ban_reason,
            "warn_count": user.warn_count,
            "created_at": user.created_at.isoformat(),
            "stats": {
                "comments": comment_count,
                "watching": history_count,
            },
        },
    }


@router.get("/my-comments")
def my_comments(
    limit: int = Query(20, ge=1, le=100),
    offset: int = 0,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """我发的评论。"""
    rows = db.execute(
        select(Comment).where(
            Comment.user_id == user.id, Comment.parent_id.is_(None),
        ).order_by(Comment.created_at.desc()).limit(limit).offset(offset)
    ).scalars().all()
    out = []
    for c in rows:
        drama = db.get(Drama, c.drama_id)
        out.append({
            "id": c.id,
            "drama_id": c.drama_id,
            "drama_title": drama.title if drama else None,
            "drama_cover": drama.cover_url if drama else None,
            "content": c.content,
            "moderation_status": c.moderation_status,
            "likes_count": c.likes_count,
            "created_at": c.created_at.isoformat(),
        })
    return {"code": 0, "data": out}


# ===== 观看历史 =====

@router.get("/watching")
def get_watching_history(
    limit: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """我的观看历史（最近看过的剧集）。"""
    rows = db.execute(
        select(WatchingHistory).where(
            WatchingHistory.user_id == user.id
        ).order_by(WatchingHistory.watched_at.desc()).limit(limit)
    ).scalars().all()
    out = []
    for h in rows:
        drama = db.get(Drama, h.drama_id)
        ep = db.get(Episode, h.episode_id)
        if drama and ep:
            out.append({
                "drama_id": drama.id,
                "drama_title": drama.title,
                "drama_cover": drama.cover_url,
                "drama_category": drama.category,
                "episodes_count": drama.episodes_count,
                "episode_id": ep.id,
                "episode_number": h.episode_number,
                "episode_title": ep.title,
                "position_seconds": h.position_seconds,
                "watched_at": h.watched_at.isoformat(),
            })
    return {"code": 0, "data": out}


@router.post("/watching")
def upsert_watching(
    body: dict,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """上报观看进度（每次播放时调用，自动 upsert）。"""
    drama_id = body.get("drama_id")
    episode_id = body.get("episode_id")
    episode_number = body.get("episode_number")
    position_seconds = body.get("position_seconds", 0)
    if not all([drama_id, episode_id, episode_number]):
        raise HTTPException(400, "缺少必要字段")

    existing = db.execute(
        select(WatchingHistory).where(
            WatchingHistory.user_id == user.id,
            WatchingHistory.drama_id == drama_id,
        )
    ).scalar_one_or_none()

    if existing:
        existing.episode_id = episode_id
        existing.episode_number = episode_number
        existing.position_seconds = position_seconds
        from datetime import datetime, timezone
        existing.watched_at = datetime.now(timezone.utc)
    else:
        h = WatchingHistory(
            user_id=user.id, drama_id=drama_id,
            episode_id=episode_id, episode_number=episode_number,
            position_seconds=position_seconds,
        )
        db.add(h)
    db.commit()
    return {"code": 0, "data": {"ok": True}}


@router.delete("/watching/{drama_id}")
def remove_watching(
    drama_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除某部剧的观看记录。"""
    rows = db.execute(
        select(WatchingHistory).where(
            WatchingHistory.user_id == user.id,
            WatchingHistory.drama_id == drama_id,
        )
    ).scalars().all()
    for r in rows:
        db.delete(r)
    db.commit()
    return {"code": 0, "data": {"ok": True}}
