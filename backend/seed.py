"""种子数据 + 补全集数脚本"""
from __future__ import annotations

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models import User, Drama, Episode, SensitiveWord

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed():
    db = SessionLocal()
    try:
        # 1. Admin
        if db.query(User).filter(User.phone == "13800000000").count() == 0:
            db.add(User(nickname="超级管理员", phone="13800000000", email="admin@julang.example",
                       password_hash=pwd_ctx.hash("admin123456"), role="admin"))
            print("✅ admin 用户")

        # 2. 普通用户
        if db.query(User).filter(User.phone == "13900000001").count() == 0:
            db.add(User(nickname="追剧小王", phone="13900000001", email="user1@julang.example",
                       password_hash=pwd_ctx.hash("123456"), role="user"))
            print("✅ 普通用户")

        # 3. 敏感词
        existing_sw = {w.word for w in db.query(SensitiveWord).all()}
        sw_data = [("赌博", 1, "涉赌"), ("违禁词A", 1, "测试"), ("加微信", 2, "引流"),
                   ("疑似词B", 2, "测试"), ("推广加群", 2, "引流")]
        for word, level, cat in sw_data:
            if word not in existing_sw:
                db.add(SensitiveWord(word=word, level=level, category=cat))
        print("✅ 敏感词")

        # 4. 剧集（不管存不存在，都补齐集数）
        drama_specs = [
            ("雾港迷踪", "悬疑", 24, 9800, ["悬疑", "民国"]),
            ("重启人生 1998", "都市", 36, 15200, ["重生", "年代"]),
            ("江南烟雨梦", "古装", 48, 7600, ["古装", "言情"]),
            ("星际求生录", "科幻", 20, 4200, ["科幻", "冒险"]),
            ("校园甜宠日记", "青春", 30, 11000, ["青春", "甜宠"]),
            ("追光者", "都市", 28, 13800, ["都市", "励志"]),
            ("山海奇谭", "古装", 40, 8900, ["古装", "奇幻"]),
            ("末日求生记", "科幻", 16, 12100, ["科幻", "末世"]),
            ("医妃倾城", "古装", 52, 16500, ["古装", "权谋"]),
            ("电竞巅峰", "都市", 22, 10200, ["都市", "电竞"]),
        ]

        drama_count_before = db.query(Drama).count()
        if drama_count_before == 0:
            for title, cat, epc, hot, tags in drama_specs:
                db.add(Drama(title=title, category=cat, episodes_count=epc, hot_score=hot,
                             status="published", tags=tags))
            db.flush()
            print(f"✅ 新增 {len(drama_specs)} 部剧")
        else:
            print(f"ℹ️ 已有 {drama_count_before} 部剧，跳过插入")

        # 5. 每部剧都补齐 episodes_count 对应的真实集数
        all_dramas = db.query(Drama).all()
        eps_added = 0
        for drama in all_dramas:
            existing = {e.number for e in db.query(Episode).filter(Episode.drama_id == drama.id).all()}
            for i in range(1, drama.episodes_count + 1):
                if i not in existing:
                    db.add(Episode(
                        drama_id=drama.id,
                        number=i,
                        title=f"第 {i} 集",
                        video_url=f"/videos/sample_{(i - 1) % 3 + 1}.mp4",
                    ))
                    eps_added += 1
        if eps_added:
            print(f"✅ 补齐 {eps_added} 集（现有 {len(all_dramas)} 部剧）")
        else:
            print(f"ℹ️ {len(all_dramas)} 部剧集数已完整")

        db.commit()
        print("\n🎉 种子数据完成！")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
