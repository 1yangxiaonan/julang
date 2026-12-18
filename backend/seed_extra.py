"""补集数 + 加新剧"""
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models import Drama, Episode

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

db = SessionLocal()
try:
    # 1. 确保 10 部剧都存在
    drama_title_map = {d.title: d for d in db.query(Drama).all()}
    for title, cat, epc, hot, tags in drama_specs:
        if title not in drama_title_map:
            db.add(Drama(title=title, category=cat, episodes_count=epc,
                        hot_score=hot, status="published", tags=tags))
            print(f"  + 新增剧: {title}")
    db.flush()

    # 2. 每部剧补全所有集数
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

    db.commit()
    print(f"\n✅ 共 {len(all_dramas)} 部剧，新增 {eps_added} 集")

    # 3. 打印汇总
    for drama in all_dramas:
        cnt = db.query(Episode).filter(Episode.drama_id == drama.id).count()
        print(f"  {drama.id:>2}. {drama.title:<12} 声明 {drama.episodes_count:>3} 集 / 实际 {cnt:>3} 集 🔥 {drama.hot_score}")
finally:
    db.close()
