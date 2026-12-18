"""add watching_history table

Revision ID: 002_watching
Revises: 001_init
Create Date: 2026-12-18 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = "002_watching"
down_revision = "001_init"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "watching_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("drama_id", sa.Integer(), sa.ForeignKey("dramas.id"), nullable=False),
        sa.Column("episode_id", sa.Integer(), sa.ForeignKey("episodes.id"), nullable=False),
        sa.Column("episode_number", sa.Integer(), nullable=False),
        sa.Column("position_seconds", sa.Integer(), server_default="0", nullable=False),
        sa.Column("watched_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_watching_history_user_id", "watching_history", ["user_id"])
    op.create_index("ix_watching_history_drama_id", "watching_history", ["drama_id"])
    op.create_index("ix_watching_history_episode_id", "watching_history", ["episode_id"])
    op.create_index("ix_watching_history_watched_at", "watching_history", ["watched_at"])
    op.create_index(
        "ix_history_user_drama", "watching_history", ["user_id", "drama_id"], unique=True
    )


def downgrade():
    op.drop_index("ix_history_user_drama", table_name="watching_history")
    op.drop_index("ix_watching_history_watched_at", table_name="watching_history")
    op.drop_index("ix_watching_history_episode_id", table_name="watching_history")
    op.drop_index("ix_watching_history_drama_id", table_name="watching_history")
    op.drop_index("ix_watching_history_user_id", table_name="watching_history")
    op.drop_table("watching_history")
