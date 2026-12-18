"""剧集 API。"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Drama, Episode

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
    d = db.get(Drama, drama_id)
    if d is None or d.status != "published":
        raise HTTPException(404, "剧集不存在")
    eps = db.execute(
        select(Episode).where(Episode.drama_id == drama_id).order_by(Episode.number)
    ).scalars().all()
    return {
        "code": 0,
        "data": {
            "id": d.id, "title": d.title, "cover_url": d.cover_url,
            "description": d.description, "category": d.category, "tags": d.tags,
            "episodes_count": d.episodes_count, "hot_score": d.hot_score,
            "episodes": [
                {"id": e.id, "number": e.number, "title": e.title, "video_url": e.video_url}
                for e in eps
            ],
        },
    }


@router.get("/{drama_id}/episodes/{ep_id}/play")
def play_episode(drama_id: int, ep_id: int, db: Session = Depends(get_db)):
    ep = db.get(Episode, ep_id)
    if ep is None or ep.drama_id != drama_id:
        raise HTTPException(404, "集数不存在")
    return {"code": 0, "data": {"video_url": ep.video_url, "duration_seconds": ep.duration_seconds}}
