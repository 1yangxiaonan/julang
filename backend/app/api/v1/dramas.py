"""剧集 API。"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.models import Drama, Episode, Comment

router = APIRouter(prefix="/dramas", tags=["dramas"])


@router.get("")
def list_dramas(
    category: str | None = None,
    keyword: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = 0,
    db: Session = Depends(get_db),
):
    stmt = select(Drama).where(Drama.status == "published")
    if category: stmt = stmt.where(Drama.category == category)
    if keyword: stmt = stmt.where(Drama.title.ilike(f"%{keyword}%"))
    rows = db.execute(stmt.order_by(Drama.hot_score.desc()).limit(limit).offset(offset)).scalars().all()
    return {
        "code": 0,
        "data": [
            {
                "id": d.id, "title": d.title, "cover_url": d.cover_url,
                "description": d.description[:200] if d.description else None,
                "category": d.category, "tags": d.tags,
                "episodes_count": d.episodes_count, "hot_score": d.hot_score,
            }
            for d in rows
        ],
    }


@router.get("/{drama_id}")
def drama_detail(drama_id: int, db: Session = Depends(get_db)):
    from app.models import Favorite, WatchingHistory
    d = db.get(Drama, drama_id)
    if d is None or d.status != "published":
        raise HTTPException(404, "剧集不存在")
    eps = db.execute(
        select(Episode).where(Episode.drama_id == drama_id).order_by(Episode.number)
    ).scalars().all()

    # 统计数据
    comments_count = db.execute(
        select(func.count(Comment.id)).where(
            Comment.drama_id == drama_id,
            Comment.moderation_status == "approved",
            Comment.is_hidden.is_(False),
        )
    ).scalar() or 0
    favorites_count = db.execute(
        select(func.count(Favorite.id)).where(Favorite.drama_id == drama_id)
    ).scalar() or 0
    watching_count = db.execute(
        select(func.count(WatchingHistory.id)).where(WatchingHistory.drama_id == drama_id)
    ).scalar() or 0
    # 热度排名（同分类内）
    rank_in_cat = db.execute(
        select(func.count(Drama.id))
        .where(Drama.category == d.category, Drama.hot_score > d.hot_score, Drama.status == "published")
    ).scalar()
    # 全站排名
    rank_all = db.execute(
        select(func.count(Drama.id))
        .where(Drama.hot_score > d.hot_score, Drama.status == "published")
    ).scalar()

    # 最近 5 条热评（带用户昵称）
    recent = db.execute(
        select(Comment)
        .options(selectinload(Comment.user))
        .where(
            Comment.drama_id == drama_id,
            Comment.moderation_status == "approved",
            Comment.is_hidden.is_(False),
        ).order_by(Comment.likes_count.desc()).limit(5)
    ).scalars().all()

    return {
        "code": 0,
        "data": {
            "id": d.id, "title": d.title, "cover_url": d.cover_url,
            "description": d.description, "category": d.category, "tags": d.tags,
            "episodes_count": d.episodes_count, "hot_score": d.hot_score,
            "rank_in_category": (rank_in_cat or 0) + 1,
            "rank_all": (rank_all or 0) + 1,
            "comments_count": comments_count,
            "favorites_count": favorites_count,
            "watching_count": watching_count,
            "episodes": [
                {"id": e.id, "number": e.number, "title": e.title, "video_url": e.video_url}
                for e in eps
            ],
            "top_comments": [
                {
                    "id": c.id, "content": c.content, "likes_count": c.likes_count,
                    "created_at": c.created_at.isoformat() if c.created_at else None,
                    "user_id": c.user_id, "user_nickname": c.user.nickname if c.user else "匿名",
                }
                for c in recent
            ],
        },
    }


@router.get("/{drama_id}/episodes/{ep_id}/play")
def play_episode(drama_id: int, ep_id: int, db: Session = Depends(get_db)):
    ep = db.get(Episode, ep_id)
    if ep is None or ep.drama_id != drama_id:
        raise HTTPException(404, "集数不存在")
    return {"code": 0, "data": {"video_url": ep.video_url, "duration_seconds": ep.duration_seconds}}


@router.get("/{drama_id}/similar")
def similar_dramas(drama_id: int, limit: int = Query(6, ge=1, le=12), db: Session = Depends(get_db)):
    """相似推荐：同分类优先，排除自己，按热度排序。"""
    d = db.get(Drama, drama_id)
    if d is None:
        raise HTTPException(404, "剧集不存在")
    stmt = select(Drama).where(
        Drama.status == "published",
        Drama.id != drama_id,
    )
    if d.category:
        stmt = stmt.where(Drama.category == d.category)
    rows = db.execute(stmt.order_by(Drama.hot_score.desc()).limit(limit)).scalars().all()
    # 如果同分类不够，补其他分类
    if len(rows) < limit:
        extra = db.execute(
            select(Drama).where(
                Drama.status == "published",
                Drama.id != drama_id,
                Drama.category != d.category,
            ).order_by(Drama.hot_score.desc()).limit(limit - len(rows))
        ).scalars().all()
        rows = list(rows) + list(extra)
    return {
        "code": 0,
        "data": [
            {
                "id": r.id, "title": r.title, "cover_url": r.cover_url,
                "category": r.category, "episodes_count": r.episodes_count,
                "hot_score": r.hot_score,
            }
            for r in rows
        ],
    }
