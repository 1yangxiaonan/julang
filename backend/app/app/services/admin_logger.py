"""管理员操作日志装饰器。"""
from __future__ import annotations

import functools
import inspect
from datetime import datetime, timezone
from typing import Any

from fastapi import Request

from app.core.database import SessionLocal
from app.models import AdminActionLog


def _get_client_ip(request: Request) -> str | None:
    xff = request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    real = request.headers.get("x-real-ip")
    if real:
        return real.strip()
    try:
        return request.client.host if request.client else None
    except Exception:
        return None


def _store_log(
    *,
    admin_id: int,
    admin_nickname: str | None,
    action: str,
    target_type: str | None = None,
    target_id: int | None = None,
    target_ids: list[int] | None = None,
    detail: str | None = None,
    ip_address: str | None = None,
) -> None:
    try:
        session = SessionLocal()
        try:
            session.add(AdminActionLog(
                admin_id=admin_id,
                admin_nickname=admin_nickname,
                action=action,
                target_type=target_type,
                target_id=target_id,
                target_ids=target_ids,
                detail=detail,
                ip_address=ip_address,
                created_at=datetime.now(timezone.utc),
            ))
            session.commit()
        except Exception:
            session.rollback()
        finally:
            session.close()
    except Exception:
        pass  # 日志失败不影响主流程


def log_admin_action(
    action: str,
    target_type: str | None = None,
    id_arg: str | None = None,
    ids_arg: str | None = None,
    detail_from_body: bool = False,
) -> Any:
    """装饰器：为 admin endpoint 自动记录操作日志。

    使用 inspect.signature 绑定参数，因此装饰器声明顺序不影响。
    """
    def decorator(func):
        sig = inspect.signature(func)

        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            result = await func(*args, **kwargs)

            bound = sig.bind_partial(*args, **kwargs)
            bound.apply_defaults()

            # 从 kwargs 拿 admin 对象（Depends 返回 User 或 int）
            admin_obj = kwargs.get("admin")
            admin_id: int | None = None
            admin_nickname: str | None = None
            if admin_obj is not None:
                if hasattr(admin_obj, "id"):
                    admin_id = admin_obj.id
                    admin_nickname = getattr(admin_obj, "nickname", None)
                else:
                    admin_id = int(admin_obj)

            if admin_id is None:
                return result

            # 目标 ID
            t_id: int | None = None
            if id_arg and id_arg in bound.arguments:
                try:
                    t_id = int(bound.arguments[id_arg])
                except (TypeError, ValueError):
                    t_id = None

            # 批量 IDs（从 body）
            t_ids: list[int] | None = None
            if ids_arg and ids_arg in bound.arguments:
                raw = bound.arguments[ids_arg]
                ids = getattr(raw, "ids", None)
                if isinstance(ids, list):
                    t_ids = ids
            else:
                body = bound.arguments.get("body")
                if body is not None:
                    ids = getattr(body, "ids", None)
                    if isinstance(ids, list):
                        t_ids = ids

            # detail（body 快照）
            detail: str | None = None
            if detail_from_body:
                body = bound.arguments.get("body")
                if body is not None:
                    try:
                        import json
                        detail = json.dumps(
                            body.model_dump() if hasattr(body, "model_dump") else body,
                            ensure_ascii=False,
                        )[:500]
                    except Exception:
                        detail = str(body)[:500]

            # IP
            ip: str | None = None
            req = bound.arguments.get("request")
            if isinstance(req, Request):
                ip = _get_client_ip(req)

            _store_log(
                admin_id=admin_id,
                admin_nickname=admin_nickname,
                action=action,
                target_type=target_type,
                target_id=t_id,
                target_ids=t_ids,
                detail=detail,
                ip_address=ip,
            )
            return result

        return wrapper
    return decorator
