"""首页聚合 API。"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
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
