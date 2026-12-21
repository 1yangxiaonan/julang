"""评论 API。"""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.core.deps import get_current_user_id
from app.models import Comment, Drama, User
from app.services.content_moderation import scan_text, record_l1_warn

router = APIRouter(prefix="/comments", tags=["comments"])


class CommentIn(BaseModel):
    drama_id: int
    content: str = Field(..., min_length=1, max_length=500)
    parent_id: int | None = None


class CommentOut(BaseModel):
    id: int
    drama_id: int
    user_id: int
    user_nickname: str
    parent_id: int | None
    content: str
    likes_count: int
    moderation_status: str = "approved"
    created_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=dict)
def list_comments(
    drama_id: int = Query(...),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(Comment)
        .options(selectinload(Comment.user))
        .where(
            Comment.drama_id == drama_id,
            Comment.is_hidden.is_(False),
            Comment.moderation_status == "approved",
        )
        .order_by(Comment.created_at.desc())
        .limit(limit).offset(offset)
    ).scalars().all()
    return {
        "code": 0,
        "data": [
            CommentOut(
                id=c.id, drama_id=c.drama_id, user_id=c.user_id,
                user_nickname=c.user.nickname, parent_id=c.parent_id,
                content=c.content, likes_count=c.likes_count,
                moderation_status=c.moderation_status,
                created_at=c.created_at.isoformat(),
            )
            for c in rows
        ],
    }


@router.get("/count", response_model=dict)
def count_comments(drama_id: int = Query(...), db: Session = Depends(get_db)):
    n = db.execute(
        select(func.count(Comment.id)).where(
            Comment.drama_id == drama_id,
            Comment.is_hidden.is_(False),
            Comment.moderation_status == "approved",
        )
    ).scalar_one()
    return {"code": 0, "data": n}


@router.post("", response_model=dict)
def create_comment(
    body: CommentIn,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if db.execute(select(Drama.id).where(Drama.id == body.drama_id)).scalar_one_or_none() is None:
        raise HTTPException(404, "剧集不存在")

    content = body.content.strip()
    hit_level, hit_words = scan_text(db, content)

    auto_ban_triggered = False
    ban_reason = None
    banned_until = None
    warn_count = 0

    if hit_level == 1:
        # 🚨 L1 违禁 — 记录警告 + 可能触发封禁
        for word in hit_words:
            should_ban, wc, until = record_l1_warn(
                db, user_id, word, content_preview=content
            )
            warn_count = wc
            if should_ban:
                auto_ban_triggered = True
                ban_reason = f"L1 敏感词自动封禁（累计 {warn_count} 次）"
                banned_until = until

        db.commit()

        if auto_ban_triggered:
            raise HTTPException(
                status_code=403,
                detail={
                    "code": "BANNED_BY_WARN",
                    "message": (
                        f"您已被临时封禁至 "
                        f"{banned_until.strftime('%Y-%m-%d %H:%M') if banned_until else ''}，"
                        f"原因：连续 {warn_count} 次违禁内容。"
                    ),
                    "warn_count": warn_count,
                    "banned_until": banned_until.isoformat() if banned_until else None,
                    "hit_words": hit_words,
                },
            )
        else:
            # 未触发封禁（还在累计期），仅拒绝本次评论
            raise HTTPException(
                status_code=400,
                detail={
                    "code": "L1_BLOCKED",
                    "message": (
                        f"评论包含违禁内容（命中：{', '.join(hit_words)}），已被系统拦截。"
                        f" 您当前累计 {warn_count}/3 次警告，再 {3 - warn_count} 次将被自动封禁 24 小时。"
                    ),
                    "warn_count": warn_count,
                    "hit_words": hit_words,
                },
            )

    if hit_level >= 2:
        status = "pending"
        auto_msg = "评论包含敏感词，已提交人工审核"
    else:
        status = "approved"
        auto_msg = "评论发布成功"

    c = Comment(
        drama_id=body.drama_id, user_id=user_id,
        parent_id=body.parent_id, content=content,
        moderation_status=status,
    )
    db.add(c)
    db.commit()
    db.refresh(c)

    user = db.get(User, user_id)
    return {
        "code": 0, "message": auto_msg,
        "data": CommentOut(
            id=c.id, drama_id=c.drama_id, user_id=c.user_id,
            user_nickname=user.nickname, parent_id=c.parent_id,
            content=c.content, likes_count=c.likes_count,
            moderation_status=c.moderation_status,
            created_at=c.created_at.isoformat(),
        ).model_dump(),
    }


@router.get("/by-user/{user_id}", response_model=dict)
def list_user_commented_dramas(
    user_id: int,
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """返回该用户评论过的剧集（去重 drama_id，按最近评论时间倒序）"""
    from sqlalchemy import text
    sql = text("""
        SELECT c.drama_id
        FROM comments c
        WHERE c.user_id = :uid
          AND c.is_hidden = false
          AND c.moderation_status = 'approved'
        GROUP BY c.drama_id
        ORDER BY MAX(c.created_at) DESC
        LIMIT :lim
    """)
    rows = db.execute(sql, {"uid": user_id, "lim": limit}).scalars().all()

    dramas = []
    for did in rows:
        d = db.get(Drama, did)
        if d:
            dramas.append({
                "id": d.id,
                "title": d.title,
                "cover_url": d.cover_url,
                "category": d.category,
                "episodes_count": d.episodes_count,
            })
    return {"code": 0, "data": dramas}


@router.get("/by-user/{user_id}/recent", response_model=dict)
def list_user_recent_comments(
    user_id: int,
    limit: int = Query(8, ge=1, le=30),
    db: Session = Depends(get_db),
):
    """公开：该用户最近发表的评论（含剧集标题）"""
    from sqlalchemy import select, desc
    rows = db.execute(
        select(Comment)
        .where(
            Comment.user_id == user_id,
            Comment.is_hidden.is_(False),
            Comment.moderation_status == "approved",
        )
        .order_by(desc(Comment.created_at))
        .limit(limit)
    ).scalars().all()

    items = []
    for c in rows:
        d = db.get(Drama, c.drama_id)
        items.append({
            "id": c.id,
            "content": c.content,
            "likes_count": c.likes_count,
            "drama_id": c.drama_id,
            "drama_title": d.title if d else "",
            "drama_cover": d.cover_url if d else None,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        })
    return {"code": 0, "data": items}


@router.post("/{comment_id}/like", response_model=dict)
def like_comment(comment_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    c = db.get(Comment, comment_id)
    if c is None:
        raise HTTPException(404, "评论不存在")
    if c.moderation_status != "approved":
        raise HTTPException(400, "该评论尚未过审")
    c.likes_count += 1
    db.commit()
    db.refresh(c)
    return {"code": 0, "data": {"likes_count": c.likes_count}}


@router.delete("/{comment_id}", response_model=dict)
def delete_comment(comment_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    c = db.get(Comment, comment_id)
    if c is None:
        raise HTTPException(404, "评论不存在")
    if c.user_id != user_id:
        raise HTTPException(403, "无权删除")
    db.delete(c)
    db.commit()
    return {"code": 0, "message": "已删除"}
