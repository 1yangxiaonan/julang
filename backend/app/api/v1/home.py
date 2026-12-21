"""首页聚合 API。"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.models import Drama, Comment, User, Favorite, WatchingHistory

router = APIRouter(prefix="/home", tags=["home"])


def _cutoff_24h() -> datetime:
    return datetime.now(timezone.utc) - timedelta(hours=24)


def _drama_dict(d: Drama) -> dict:
    return {
        "id": d.id,
        "title": d.title,
        "cover_url": d.cover_url,
        "category": d.category,
        "hot_score": d.hot_score,
        "episodes_count": d.episodes_count,
    }


@router.get("")
def home(db: Session = Depends(get_db)):
    published = Drama.status == "published"

    # --- 1. 热度 TOP 10 ---
    trending = db.execute(
        select(Drama).where(published).order_by(Drama.hot_score.desc()).limit(10)
    ).scalars().all()

    # --- 2. 最新上架 ---
    latest = db.execute(
        select(Drama).where(published).order_by(Drama.created_at.desc()).limit(10)
    ).scalars().all()

    # --- 3. 分类精选（按热度取前 4 大类）---
    CATEGORIES = ["古装", "都市", "科幻", "悬疑"]
    category_rows = {}
    for cat in CATEGORIES:
        rows = db.execute(
            select(Drama).where(published, Drama.category == cat)
            .order_by(Drama.hot_score.desc()).limit(4)
        ).scalars().all()
        if rows:
            category_rows[cat] = [_drama_dict(d) for d in rows]

    # 青春 + 奇幻 合并为一组"其它热门"
    other_rows = db.execute(
        select(Drama).where(published, Drama.category.in_(["青春", "奇幻", "武侠", "末世"]))
        .order_by(Drama.hot_score.desc()).limit(6)
    ).scalars().all()
    if other_rows:
        category_rows["其它热门"] = [_drama_dict(d) for d in other_rows]

    # --- 4. 社区动态：最新评论（含用户昵称 + 剧集）---
    recent_comments_rows = db.execute(
        select(Comment)
        .options(selectinload(Comment.user))
        .where(
            Comment.is_hidden.is_(False),
            Comment.moderation_status == "approved",
        )
        .order_by(desc(Comment.created_at))
        .limit(8)
    ).scalars().all()
    recent_comments = []
    for c in recent_comments_rows:
        d = db.get(Drama, c.drama_id)
        recent_comments.append({
            "id": c.id,
            "content": c.content[:80] + ("…" if len(c.content) > 80 else ""),
            "likes_count": c.likes_count,
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "user_id": c.user_id,
            "user_nickname": c.user.nickname if c.user else "匿名",
            "drama_id": c.drama_id,
            "drama_title": d.title if d else "",
            "drama_cover": d.cover_url if d else None,
        })

    # --- 5. 活跃剧友（评论数 TOP 3）---
    active_users_rows = db.execute(
        select(
            Comment.user_id,
            func.count(Comment.id).label("cnt"),
        )
        .where(Comment.moderation_status == "approved", Comment.is_hidden.is_(False))
        .group_by(Comment.user_id)
        .order_by(desc("cnt"))
        .limit(3)
    ).all()
    active_users = []
    for uid, cnt in active_users_rows:
        u = db.get(User, uid)
        if u:
            active_users.append({
                "id": u.id,
                "nickname": u.nickname,
                "comments_count": cnt,
            })

    # --- 6. 观看进度 TOP（有观看历史的剧集，取评论多的）---
    hot_with_comments = db.execute(
        select(Drama, func.count(Comment.id).label("cc"))
        .join(Comment, Comment.drama_id == Drama.id, isouter=True)
        .where(published)
        .group_by(Drama.id)
        .order_by(desc("cc"), Drama.hot_score.desc())
        .limit(6)
    ).all()
    buzz_dramas = []
    for d, cc in hot_with_comments:
        buzz_dramas.append({
            **_drama_dict(d),
            "comments_count": cc,
        })

    # --- 统计 ---
    cutoff = _cutoff_24h()
    comments_24h = db.execute(
        select(func.count(Comment.id)).where(Comment.created_at >= cutoff)
    ).scalar_one()

    return {
        "code": 0,
        "data": {
            "trending": [_drama_dict(d) for d in trending],
            "latest": [_drama_dict(d) for d in latest],
            "category_rows": category_rows,
            "buzz_dramas": buzz_dramas,
            "recent_comments": recent_comments,
            "active_users": active_users,
            "stats": {
                "dramas_total": db.execute(
                    select(func.count(Drama.id)).where(published)
                ).scalar_one(),
                "comments_24h": comments_24h,
                "users_total": db.execute(
                    select(func.count(User.id)).where(User.status == "active")
                ).scalar_one(),
            },
        },
    }


@router.get("/stats")
def home_stats(db: Session = Depends(get_db)):
    """轻量级统计（首页用）。"""
    cutoff = _cutoff_24h()
    return {
        "code": 0,
        "data": {
            "dramas_total": db.execute(
                select(func.count(Drama.id)).where(Drama.status == "published")
            ).scalar_one(),
            "comments_24h": db.execute(
                select(func.count(Comment.id)).where(Comment.created_at >= cutoff)
            ).scalar_one(),
        },
    }


@router.get("/search")
def search(
    q: str = Query(..., min_length=1, max_length=64),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """全站搜索：剧名 + 描述。路径 /api/v1/home/search 避免与 dramas/{id} 冲突。"""
    like = f"%{q}%"
    rows = db.execute(
        select(Drama).where(
            Drama.status == "published",
            (Drama.title.ilike(like)) | (Drama.description.ilike(like)),
        ).order_by(Drama.hot_score.desc()).limit(limit)
    ).scalars().all()
    return {
        "code": 0,
        "data": {
            "total": len(rows),
            "items": [
                _drama_dict(r) for r in rows
            ],
        },
    }
