from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Boolean, Text, DateTime, ForeignKey, JSON, Index
)
from sqlalchemy.orm import relationship

from app.core.database import Base


def _now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    nickname = Column(String(64), nullable=False)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    email = Column(String(128), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    avatar = Column(String(512), nullable=True)
    role = Column(String(16), default="user", nullable=False)          # user / admin
    status = Column(String(16), default="active", nullable=False)       # active / banned
    banned_until = Column(DateTime, nullable=True)                      # 临时封禁到期时间
    ban_reason = Column(Text, nullable=True)                            # 封禁原因
    # 风控字段（L1 命中累计）
    warn_count = Column(Integer, default=0, nullable=False)             # 当前窗口内累计次数
    warn_first_at = Column(DateTime, nullable=True)                     # 当前窗口起点
    created_at = Column(DateTime, default=_now, nullable=False)

    comments = relationship("Comment", back_populates="user")
    favorites = relationship("Favorite", back_populates="user")


class Drama(Base):
    __tablename__ = "dramas"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    original_title = Column(String(200), nullable=True)
    cover_url = Column(String(512), nullable=True)
    description = Column(Text, nullable=True)
    category = Column(String(32), nullable=True)
    tags = Column(JSON, nullable=True)                  # list[str]
    episodes_count = Column(Integer, default=0)
    duration_seconds = Column(Integer, nullable=True)
    status = Column(String(16), default="draft", nullable=False)  # draft / published
    hot_score = Column(Integer, default=0)
    created_at = Column(DateTime, default=_now, nullable=False)
    updated_at = Column(DateTime, default=_now, onupdate=_now, nullable=False)

    episodes = relationship("Episode", back_populates="drama", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="drama")


class Episode(Base):
    __tablename__ = "episodes"

    id = Column(Integer, primary_key=True)
    drama_id = Column(Integer, ForeignKey("dramas.id"), nullable=False, index=True)
    number = Column(Integer, nullable=False)           # 第几集
    title = Column(String(200), nullable=True)
    video_url = Column(String(512), nullable=False)
    duration_seconds = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=_now, nullable=False)

    drama = relationship("Drama", back_populates="episodes")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True)
    drama_id = Column(Integer, ForeignKey("dramas.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    parent_id = Column(Integer, ForeignKey("comments.id"), nullable=True, index=True)
    content = Column(Text, nullable=False)
    moderation_status = Column(String(16), default="approved", nullable=False)
    is_hidden = Column(Boolean, default=False, nullable=False)
    likes_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=_now, nullable=False, index=True)

    drama = relationship("Drama", back_populates="comments")
    user = relationship("User", back_populates="comments")
    parent = relationship("Comment", remote_side=[id], back_populates="replies")
    replies = relationship("Comment", back_populates="parent")


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    drama_id = Column(Integer, ForeignKey("dramas.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=_now, nullable=False)

    user = relationship("User", back_populates="favorites")


class SensitiveWord(Base):
    __tablename__ = "sensitive_words"

    id = Column(Integer, primary_key=True)
    word = Column(String(128), nullable=False, index=True)
    level = Column(Integer, default=2, nullable=False)     # 1=违禁 / 2=疑似
    category = Column(String(32), nullable=True)
    enabled = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=_now, nullable=False)


class AdminActionLog(Base):
    __tablename__ = "admin_action_logs"

    id = Column(Integer, primary_key=True)
    admin_id = Column(Integer, nullable=False, index=True)
    admin_nickname = Column(String(64), nullable=True)
    action = Column(String(64), nullable=False, index=True)
    target_type = Column(String(32), nullable=True)
    target_id = Column(Integer, nullable=True)
    target_ids = Column(JSON, nullable=True)              # 批量操作 [int]
    detail = Column(Text, nullable=True)
    ip_address = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=_now, nullable=False, index=True)


class WarnRecord(Base):
    """用户被 L1 敏感词命中的记录（用于 24h 窗口内计数）。"""
    __tablename__ = "warn_records"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    source = Column(String(32), default="comment", nullable=False)   # comment / nickname / bio
    hit_word = Column(String(128), nullable=False)
    content_preview = Column(String(256), nullable=True)
    created_at = Column(DateTime, default=_now, nullable=False, index=True)

    __table_args__ = (
        Index("ix_warn_user_time", "user_id", "created_at"),
    )


class WatchingHistory(Base):
    """用户观看历史（续播用）。"""
    __tablename__ = "watching_history"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    drama_id = Column(Integer, ForeignKey("dramas.id"), nullable=False, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=False, index=True)
    episode_number = Column(Integer, nullable=False)
    position_seconds = Column(Integer, default=0, nullable=False)
    watched_at = Column(DateTime, default=_now, nullable=False, index=True)

    __table_args__ = (
        Index("ix_history_user_drama", "user_id", "drama_id", unique=True),
    )
