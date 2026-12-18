"""批量插入观看历史 + 收藏 — 让用户中心不再空洞。"""
from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timezone, timedelta
import random

from app.core.database import SessionLocal
from app.models import User, Drama, Episode, WatchingHistory, Favorite

db = SessionLocal()
now = datetime.now(timezone.utc)

users = db.query(User).filter(User.status == "active").all()
dramas = db.query(Drama).filter(Drama.status == "published").all()

print(f"Users: {len(users)}, Dramas: {len(dramas)}")

# === 观看历史 ===
wh_count = 0
for user in users:
    # 每个用户追 4-7 部剧
    n_dramas = random.randint(4, 7)
    picks = random.sample(dramas, min(n_dramas, len(dramas)))
    for d in picks:
        eps = db.query(Episode).filter(Episode.drama_id == d.id).all()
        if not eps:
            continue
        ep = random.choice(eps)
        db.add(WatchingHistory(
            user_id=user.id, drama_id=d.id, episode_id=ep.id,
            episode_number=ep.number,
            position_seconds=random.randint(0, ep.duration_seconds or 1800),
            watched_at=now - timedelta(
                days=random.randint(0, 30),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59),
            ),
        ))
        wh_count += 1

# === 收藏 ===
fav_count = 0
for user in users:
    n_dramas = random.randint(3, 6)
    picks = random.sample(dramas, min(n_dramas, len(dramas)))
    for d in picks:
        existing = db.query(Favorite).filter(Favorite.user_id == user.id, Favorite.drama_id == d.id).first()
        if existing:
            continue
        db.add(Favorite(
            user_id=user.id, drama_id=d.id,
            created_at=now - timedelta(days=random.randint(0, 60)),
        ))
        fav_count += 1

db.commit()
db.close()
print(f"✅ watching_history: {wh_count}, favorites: {fav_count}")
