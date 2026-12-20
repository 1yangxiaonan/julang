"""首页聚合 API。"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Drama, Comment

router = APIRouter(prefix="/home", tags=["home"])


def _cutoff_24h() -> datetime:
    return datetime.now(timezone.utc) - timedelta(hours=24)


@router.get("")
def home(db: Session = Depends(get_db)):
    published = Drama.status == "published"
    trending = db.execute(
        select(Drama).where(published).order_by(Drama.hot_score.desc()).limit(5)
    ).scalars().all()
    latest = db.execute(
        select(Drama).where(published).order_by(Drama.created_at.desc()).limit(6)
    ).scalars().all()
    cutoff = _cutoff_24h()
    comments_24h = db.execute(
        select(func.count(Comment.id)).where(Comment.created_at >= cutoff)
    ).scalar_one()
    return {
        "code": 0,
        "data": {
            "trending": [
                {"id": d.id, "title": d.title, "cover_url": d.cover_url, "hot_score": d.hot_score, "episodes_count": d.episodes_count}
                for d in trending
            ],
            "latest": [
                {"id": d.id, "title": d.title, "cover_url": d.cover_url, "category": d.category, "hot_score": d.hot_score, "episodes_count": d.episodes_count}
                for d in latest
            ],
            "stats": {
                "dramas_total": db.execute(select(func.count(Drama.id)).where(published)).scalar_one(),
                "comments_24h": comments_24h,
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
                {
                    "id": r.id, "title": r.title, "cover_url": r.cover_url,
                    "category": r.category, "episodes_count": r.episodes_count,
                    "hot_score": r.hot_score,
                }
                for r in rows
            ],
        },
    }
