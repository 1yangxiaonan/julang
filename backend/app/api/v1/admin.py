"""管理员 API。"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_admin
from app.models import (
    AdminActionLog, Comment, Drama, Episode, Favorite,
    SensitiveWord, User, WarnRecord,
)
from app.services.admin_logger import log_admin_action
from passlib.context import CryptContext

router = APIRouter(prefix="/admin", tags=["admin"])
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ====== Pydantic 体 ======
class DramaIn(BaseModel):
    title: str = Field(..., max_length=200)
    original_title: str | None = None
    cover_url: str | None = None
    description: str | None = None
    category: str | None = None
    tags: list[str] | None = None
    episodes_count: int = 0
    duration_seconds: int | None = None


class DramaUpdateIn(DramaIn):
    pass


class SensitiveWordIn(BaseModel):
    word: str = Field(..., max_length=128)
    level: int = Field(..., ge=1, le=2)
    category: str | None = None


class BatchIdsBody(BaseModel):
    ids: list[int] = Field(..., min_length=1)


class CommentModerateIn(BaseModel):
    reason: str | None = None


# ====== Dashboard ======
@router.get("/stats")
def stats(db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    return {
        "code": 0,
        "data": {
            "users_total": db.execute(select(func.count(User.id))).scalar_one(),
            "users_banned": db.execute(
                select(func.count(User.id)).where(User.status == "banned")
            ).scalar_one(),
            "dramas_total": db.execute(select(func.count(Drama.id))).scalar_one(),
            "dramas_published": db.execute(
                select(func.count(Drama.id)).where(Drama.status == "published")
            ).scalar_one(),
            "episodes_total": db.execute(select(func.count(Episode.id))).scalar_one(),
            "comments_total": db.execute(select(func.count(Comment.id))).scalar_one(),
            "comment_pending": db.execute(
                select(func.count(Comment.id)).where(Comment.moderation_status == "pending")
            ).scalar_one(),
            "comment_approved": db.execute(
                select(func.count(Comment.id)).where(Comment.moderation_status == "approved")
            ).scalar_one(),
            "comment_rejected": db.execute(
                select(func.count(Comment.id)).where(Comment.moderation_status == "rejected")
            ).scalar_one(),
            "warn_records_24h": db.execute(
                select(func.count(WarnRecord.id)).where(
                    WarnRecord.created_at >= datetime.now(timezone.utc).replace(microsecond=0) - __import__("datetime").timedelta(hours=24)
                )
            ).scalar_one(),
        },
    }


# ====== Dramas ======
@router.get("/dramas")
def list_dramas(status: Optional[str] = None, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    stmt = select(Drama).order_by(Drama.id.desc())
    if status:
        stmt = stmt.where(Drama.status == status)
    rows = db.execute(stmt).scalars().all()
    return {"code": 0, "data": [{"id": d.id, "title": d.title, "status": d.status, "hot_score": d.hot_score, "episodes_count": d.episodes_count, "created_at": d.created_at.isoformat()} for d in rows]}


@router.post("/dramas")
@log_admin_action(action="drama.create", target_type="drama", detail_from_body=True)
async def create_drama(body: DramaIn, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    d = Drama(**body.model_dump())
    db.add(d); db.commit(); db.refresh(d)
    return {"code": 0, "message": "创建成功", "data": {"id": d.id}}


@router.put("/dramas/{drama_id}")
@log_admin_action(action="drama.update", target_type="drama", id_arg="drama_id", detail_from_body=True)
async def update_drama(drama_id: int, body: DramaUpdateIn, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    d = db.get(Drama, drama_id)
    if d is None:
        raise HTTPException(404, "剧集不存在")
    for k, v in body.model_dump().items():
        setattr(d, k, v)
    db.commit(); db.refresh(d)
    return {"code": 0, "message": "更新成功"}


@router.delete("/dramas/{drama_id}")
@log_admin_action(action="drama.delete", target_type="drama", id_arg="drama_id")
async def delete_drama(drama_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    d = db.get(Drama, drama_id)
    if d is None:
        raise HTTPException(404, "剧集不存在")
    db.delete(d); db.commit()
    return {"code": 0, "message": "已删除"}


@router.post("/dramas/{drama_id}/publish")
@log_admin_action(action="drama.publish", target_type="drama", id_arg="drama_id")
async def publish_drama(drama_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    d = db.get(Drama, drama_id)
    if d is None:
        raise HTTPException(404, "剧集不存在")
    d.status = "published"; db.commit()
    return {"code": 0, "message": "已上架"}


@router.post("/dramas/{drama_id}/offline")
@log_admin_action(action="drama.offline", target_type="drama", id_arg="drama_id")
async def offline_drama(drama_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    d = db.get(Drama, drama_id)
    if d is None:
        raise HTTPException(404, "剧集不存在")
    d.status = "draft"; db.commit()
    return {"code": 0, "message": "已下架"}


# 批量剧集
@router.post("/dramas/batch-publish")
@log_admin_action(action="drama.batch_publish", target_type="drama", ids_arg="body", detail_from_body=True)
async def batch_publish_dramas(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(Drama).where(Drama.id.in_(body.ids))).scalars().all()
    for d in r: d.status = "published"
    db.commit()
    return {"code": 0, "data": {"count": len(r)}}


@router.post("/dramas/batch-offline")
@log_admin_action(action="drama.batch_offline", target_type="drama", ids_arg="body", detail_from_body=True)
async def batch_offline_dramas(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(Drama).where(Drama.id.in_(body.ids))).scalars().all()
    for d in r: d.status = "draft"
    db.commit()
    return {"code": 0, "data": {"count": len(r)}}


@router.delete("/dramas/batch")
@log_admin_action(action="drama.batch_delete", target_type="drama", ids_arg="body", detail_from_body=True)
async def batch_delete_dramas(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(Drama).where(Drama.id.in_(body.ids))).scalars().all()
    for d in r: db.delete(d)
    db.commit()
    return {"code": 0, "data": {"count": len(r)}}


# ====== Users ======
@router.get("/users")
def list_users(status: Optional[str] = None, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    stmt = select(User).order_by(User.id.desc())
    if status: stmt = stmt.where(User.status == status)
    rows = db.execute(stmt).scalars().all()
    return {"code": 0, "data": [{"id": u.id, "nickname": u.nickname, "phone": u.phone, "email": u.email, "status": u.status, "role": u.role, "warn_count": u.warn_count, "banned_until": u.banned_until.isoformat() if u.banned_until else None, "ban_reason": u.ban_reason, "created_at": u.created_at.isoformat()} for u in rows]}


@router.post("/users/{user_id}/ban")
@log_admin_action(action="user.ban", target_type="user", id_arg="user_id", detail_from_body=True)
async def ban_user(user_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    u = db.get(User, user_id)
    if u is None: raise HTTPException(404, "用户不存在")
    u.status = "banned"; u.ban_reason = "管理员封禁"; u.banned_until = None; db.commit()
    return {"code": 0, "message": "已封禁"}


@router.post("/users/{user_id}/unban")
@log_admin_action(action="user.unban", target_type="user", id_arg="user_id")
async def unban_user(user_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    u = db.get(User, user_id)
    if u is None: raise HTTPException(404, "用户不存在")
    u.status = "active"; u.banned_until = None; u.ban_reason = None; db.commit()
    return {"code": 0, "message": "已解封"}


@router.post("/users/batch-ban")
@log_admin_action(action="user.batch_ban", target_type="user", ids_arg="body", detail_from_body=True)
async def batch_ban_users(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(User).where(User.id.in_(body.ids), User.role != "admin")).scalars().all()
    for u in r: u.status = "banned"; u.ban_reason = "批量封禁"
    db.commit()
    return {"code": 0, "data": {"count": len(r)}}


@router.post("/users/batch-unban")
@log_admin_action(action="user.batch_unban", target_type="user", ids_arg="body", detail_from_body=True)
async def batch_unban_users(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(User).where(User.id.in_(body.ids))).scalars().all()
    for u in r: u.status = "active"; u.banned_until = None; u.ban_reason = None
    db.commit()
    return {"code": 0, "data": {"count": len(r)}}


# ====== Comments ======
@router.get("/comments")
def list_comments(
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = 0,
    db: Session = Depends(get_db), admin=Depends(get_current_admin),
):
    stmt = select(Comment)
    if status: stmt = stmt.where(Comment.moderation_status == status)
    if keyword: stmt = stmt.where(Comment.content.ilike(f"%{keyword}%"))
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    rows = db.execute(stmt.order_by(Comment.created_at.desc()).limit(limit).offset(offset)).scalars().all()
    return {"code": 0, "data": {
        "total": total,
        "items": [{"id": c.id, "drama_id": c.drama_id, "user_id": c.user_id, "content": c.content[:120], "moderation_status": c.moderation_status, "is_hidden": c.is_hidden, "created_at": c.created_at.isoformat()} for c in rows],
    }}


@router.post("/comments/{comment_id}/approve")
@log_admin_action(action="comment.approve", target_type="comment", id_arg="comment_id")
async def approve_comment(comment_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    c = db.get(Comment, comment_id)
    if c is None: raise HTTPException(404, "评论不存在")
    c.moderation_status = "approved"; db.commit()
    return {"code": 0, "message": "已通过"}


@router.post("/comments/{comment_id}/reject")
@log_admin_action(action="comment.reject", target_type="comment", id_arg="comment_id", detail_from_body=True)
async def reject_comment(comment_id: int, request: Request, body: CommentModerateIn | None = None, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    c = db.get(Comment, comment_id)
    if c is None: raise HTTPException(404, "评论不存在")
    c.moderation_status = "rejected"; db.commit()
    return {"code": 0, "message": "已驳回"}


@router.post("/comments/{comment_id}/hide")
@log_admin_action(action="comment.hide", target_type="comment", id_arg="comment_id")
async def hide_comment(comment_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    c = db.get(Comment, comment_id)
    if c is None: raise HTTPException(404, "评论不存在")
    c.is_hidden = True; db.commit()
    return {"code": 0, "message": "已隐藏"}


@router.delete("/comments/{comment_id}")
@log_admin_action(action="comment.delete", target_type="comment", id_arg="comment_id")
async def delete_comment(comment_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    c = db.get(Comment, comment_id)
    if c is None: raise HTTPException(404, "评论不存在")
    db.delete(c); db.commit()
    return {"code": 0, "message": "已删除"}


# 批量评论
@router.post("/comments/batch-approve")
@log_admin_action(action="comment.batch_approve", target_type="comment", ids_arg="body", detail_from_body=True)
async def batch_approve_comments(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(Comment).where(Comment.id.in_(body.ids))).scalars().all()
    for c in r: c.moderation_status = "approved"
    db.commit()
    return {"code": 0, "data": {"count": len(r)}}


@router.post("/comments/batch-reject")
@log_admin_action(action="comment.batch_reject", target_type="comment", ids_arg="body", detail_from_body=True)
async def batch_reject_comments(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(Comment).where(Comment.id.in_(body.ids))).scalars().all()
    for c in r: c.moderation_status = "rejected"
    db.commit()
    return {"code": 0, "data": {"count": len(r)}}


@router.delete("/comments/batch")
@log_admin_action(action="comment.batch_delete", target_type="comment", ids_arg="body", detail_from_body=True)
async def batch_delete_comments(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(Comment).where(Comment.id.in_(body.ids))).scalars().all()
    for c in r: db.delete(c)
    db.commit()
    return {"code": 0, "data": {"count": len(r)}}


# ====== Sensitive Words ======
@router.get("/sensitive-words")
def list_sw(level: Optional[int] = None, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    stmt = select(SensitiveWord).order_by(SensitiveWord.id.desc())
    if level is not None: stmt = stmt.where(SensitiveWord.level == level)
    rows = db.execute(stmt).scalars().all()
    return {"code": 0, "data": [{"id": w.id, "word": w.word, "level": w.level, "category": w.category, "enabled": w.enabled} for w in rows]}


@router.post("/sensitive-words")
@log_admin_action(action="sensitive_word.create", target_type="sensitive_word", detail_from_body=True)
async def create_sw(body: SensitiveWordIn, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    w = SensitiveWord(**body.model_dump()); db.add(w); db.commit(); db.refresh(w)
    return {"code": 0, "message": "创建成功", "data": {"id": w.id}}


@router.put("/sensitive-words/{sw_id}")
@log_admin_action(action="sensitive_word.update", target_type="sensitive_word", id_arg="sw_id", detail_from_body=True)
async def update_sw(sw_id: int, body: SensitiveWordIn, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    w = db.get(SensitiveWord, sw_id)
    if w is None: raise HTTPException(404, "不存在")
    for k, v in body.model_dump().items(): setattr(w, k, v)
    db.commit(); return {"code": 0, "message": "更新成功"}


@router.delete("/sensitive-words/{sw_id}")
@log_admin_action(action="sensitive_word.delete", target_type="sensitive_word", id_arg="sw_id")
async def delete_sw(sw_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    w = db.get(SensitiveWord, sw_id)
    if w is None: raise HTTPException(404, "不存在")
    db.delete(w); db.commit(); return {"code": 0, "message": "已删除"}


@router.post("/sensitive-words/{sw_id}/toggle")
@log_admin_action(action="sensitive_word.toggle", target_type="sensitive_word", id_arg="sw_id")
async def toggle_sw(sw_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    w = db.get(SensitiveWord, sw_id)
    if w is None: raise HTTPException(404, "不存在")
    w.enabled = not w.enabled; db.commit()
    return {"code": 0, "data": {"enabled": w.enabled}}


@router.post("/sensitive-words/batch-enable")
@log_admin_action(action="sensitive_word.batch_enable", target_type="sensitive_word", ids_arg="body", detail_from_body=True)
async def batch_enable_sw(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(SensitiveWord).where(SensitiveWord.id.in_(body.ids))).scalars().all()
    for w in r: w.enabled = True; db.commit()
    return {"code": 0, "data": {"count": len(r)}}


@router.post("/sensitive-words/batch-disable")
@log_admin_action(action="sensitive_word.batch_disable", target_type="sensitive_word", ids_arg="body", detail_from_body=True)
async def batch_disable_sw(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(SensitiveWord).where(SensitiveWord.id.in_(body.ids))).scalars().all()
    for w in r: w.enabled = False; db.commit()
    return {"code": 0, "data": {"count": len(r)}}


@router.delete("/sensitive-words/batch")
@log_admin_action(action="sensitive_word.batch_delete", target_type="sensitive_word", ids_arg="body", detail_from_body=True)
async def batch_delete_sw(body: BatchIdsBody, request: Request, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    r = db.execute(select(SensitiveWord).where(SensitiveWord.id.in_(body.ids))).scalars().all()
    for w in r: db.delete(w); db.commit()
    return {"code": 0, "data": {"count": len(r)}}


# ====== Action Logs ======
@router.get("/action-logs")
def list_action_logs(
    page: int = 1,
    size: int = Query(50, ge=1, le=200),
    keyword: Optional[str] = None,
    admin_id: Optional[int] = None,
    action: Optional[str] = None,
    target_type: Optional[str] = None,
    db: Session = Depends(get_db), admin=Depends(get_current_admin),
):
    stmt = select(AdminActionLog)
    if keyword: stmt = stmt.where(AdminActionLog.detail.ilike(f"%{keyword}%") | AdminActionLog.action.ilike(f"%{keyword}%"))
    if admin_id: stmt = stmt.where(AdminActionLog.admin_id == admin_id)
    if action: stmt = stmt.where(AdminActionLog.action == action)
    if target_type: stmt = stmt.where(AdminActionLog.target_type == target_type)
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    rows = db.execute(stmt.order_by(AdminActionLog.created_at.desc()).limit(size).offset((page - 1) * size)).scalars().all()
    return {
        "code": 0,
        "data": {
            "total": total,
            "items": [
                {
                    "id": l.id, "admin_id": l.admin_id, "admin_nickname": l.admin_nickname,
                    "action": l.action, "target_type": l.target_type, "target_id": l.target_id,
                    "target_ids": l.target_ids, "detail": l.detail, "ip_address": l.ip_address,
                    "created_at": l.created_at.isoformat(),
                }
                for l in rows
            ],
        },
    }
