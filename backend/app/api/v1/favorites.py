"""收藏 API。"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_id
from app.models import Favorite, Drama

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("/by-user/{user_id}")
def list_public_favorites(
    user_id: int,
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """公开：查看某用户的收藏列表"""
    rows = db.execute(
        select(Favorite).where(Favorite.user_id == user_id).order_by(
            Favorite.created_at.desc()
        ).limit(limit)
    ).scalars().all()
    dramas = []
    for f in rows:
        d = db.get(Drama, f.drama_id)
        if d:
            dramas.append({
                "id": d.id, "title": d.title, "cover_url": d.cover_url,
                "category": d.category, "episodes_count": d.episodes_count,
            })
    return {"code": 0, "data": dramas}


@router.get("")
def list_favorites(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    rows = db.execute(
        select(Favorite).where(Favorite.user_id == user_id).order_by(Favorite.created_at.desc())
    ).scalars().all()
    dramas = []
    for f in rows:
        d = db.get(Drama, f.drama_id)
        if d:
            dramas.append({
                "drama_id": d.id, "title": d.title, "cover_url": d.cover_url,
                "episodes_count": d.episodes_count, "created_at": f.created_at.isoformat(),
            })
    return {"code": 0, "data": dramas}


@router.post("/{drama_id}")
def add_favorite(drama_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    if db.get(Drama, drama_id) is None:
        raise HTTPException(404, "剧集不存在")
    exists = db.execute(
        select(Favorite).where(Favorite.user_id == user_id, Favorite.drama_id == drama_id)
    ).scalar_one_or_none()
    if exists:
        return {"code": 0, "message": "已收藏"}
    db.add(Favorite(user_id=user_id, drama_id=drama_id))
    db.commit()
    return {"code": 0, "message": "收藏成功"}


@router.delete("/{drama_id}")
def remove_favorite(drama_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    f = db.execute(
        select(Favorite).where(Favorite.user_id == user_id, Favorite.drama_id == drama_id)
    ).scalar_one_or_none()
    if f is None:
        raise HTTPException(404, "未收藏")
    db.delete(f); db.commit()
    return {"code": 0, "message": "已取消"}
