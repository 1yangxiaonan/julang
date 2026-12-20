"""敏感词检测 + 自动封禁。"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.core.config import get_settings
from app.models import SensitiveWord, User, WarnRecord


def scan_text(db: Session, text: str) -> tuple[int, list[str]]:
    """扫描文本中的敏感词。

    Returns:
        (最高命中等级, 命中词列表)
        level=1 违禁（拒绝 + 累计警告）, level=2 疑似（转 pending）
    """
    if not text:
        return 0, []

    rows = db.execute(
        select(SensitiveWord.word, SensitiveWord.level).where(SensitiveWord.enabled.is_(True))
    ).all()
    if not rows:
        return 0, []

    text_lower = text.lower()
    max_level = 0
    hits: list[str] = []
    for word, level in rows:
        if word and word.lower() in text_lower:
            hits.append(word)
            max_level = max(max_level, level)
    return max_level, hits


def record_l1_warn(
    db: Session,
    user_id: int,
    hit_word: str,
    content_preview: str | None = None,
    source: str = "comment",
) -> tuple[bool, int, datetime | None]:
    """记录一次 L1 违禁命中并判断是否需要自动封禁。

    Returns:
        (should_ban, current_warn_count, banned_until)
        should_ban=True 时调用方应将用户置为 banned。
    """
    settings = get_settings()
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(hours=settings.WARN_WINDOW_HOURS)

    # 1. 写入 WarnRecord
    db.add(WarnRecord(
        user_id=user_id,
        source=source,
        hit_word=hit_word,
        content_preview=(content_preview or "")[:250],
        created_at=now,
    ))
    db.flush()  # 让 count 查询能看到刚写入的记录

    # 2. 查 24h 窗口内的 L1 命中次数
    count_row = db.execute(
        select(func.count(WarnRecord.id)).where(
            WarnRecord.user_id == user_id,
            WarnRecord.created_at >= window_start,
        )
    ).scalar_one()

    warn_count = int(count_row)

    # 3. 判断是否触发封禁
    should_ban = warn_count >= settings.WARN_THRESHOLD
    banned_until = None
    if should_ban:
        banned_until = now + timedelta(hours=settings.BAN_HOURS)

    # 4. 更新 User 的 warn_count 字段（展示用）
    user = db.get(User, user_id)
    if user is not None:
        user.warn_count = warn_count
        user.warn_first_at = window_start
        if should_ban:
            user.status = "banned"
            user.banned_until = banned_until
            user.ban_reason = (
                f"L1 敏感词自动封禁：{warn_count} 次命中，最近命中「{hit_word}」"
            )

    return should_ban, warn_count, banned_until
