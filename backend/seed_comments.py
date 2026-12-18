"""批量生成评论种子数据 — 让全站内容充实。一次性脚本。"""
from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timezone, timedelta
import random

from app.core.database import SessionLocal
from app.models import User, Drama, Comment

db = SessionLocal()

# 1. 拿所有活跃用户和剧集
users = db.query(User).filter(User.status == "active").all()
dramas = db.query(Drama).filter(Drama.status == "published").all()

# 2. 真实感评论模板（按类型分）
DRAMA_COMMENTS = {
    "悬疑": [
        "节奏太好了！每一集都有新线索，根本停不下来",
        "凶手到底是谁啊！求求编剧快更",
        "开头就吓到我了，配乐太有氛围感",
        "反转来得猝不及防，鸡皮疙瘩都起来了",
        "主角智商在线，不像某些剧主角是为了送人头",
        "这个伏笔埋得太深了，二刷才看懂",
        "弹幕全在猜凶手，笑死",
        "最后 5 分钟封神了，直接拍案叫绝",
    ],
    "古装": [
        "服化道真的绝，一看就是花了心思的",
        "这个皇帝好萌啊，反差感拉满",
        "朝堂戏太好看了，全是老戏骨飙戏",
        "女主这个造型简直仙女下凡",
        "OST 单曲循环中，配着剧情泪崩",
        "原著党表示还原度很高了",
        "这个反派我恨得牙痒痒",
        "看完想穿汉服出门了",
    ],
    "科幻": [
        "特效不五毛，看得出预算在烧",
        "世界观设定好宏大，导演有点东西",
        "这个设定让我想起了《三体》",
        "太空那段看得我手心冒汗",
        "科幻迷狂喜！硬核设定",
        "人类命运共同体主题升华得不错",
        "AI 那个角色太戳了，最后看哭",
        "宇宙的浪漫谁懂啊",
    ],
    "青春": [
        "好甜好甜好甜，嗑到了嗑到了",
        "校园剧天花板！想起我的学生时代",
        "男主笑起来我没了啊啊啊",
        "这才是青春该有的样子啊",
        "想回到那个夏天再上一次大学",
        "闺蜜情比爱情还好哭",
        "操场那段我循环了 N 遍",
        "BGM 太应景了，QQ 音乐安排",
    ],
    "都市": [
        "打工人看了共鸣满满，太真实了",
        "这个职场套路我熟哈哈哈哈",
        "女主独立搞事业的样子好飒",
        "上海取景好有味道，想起加班的日子",
        "这剧告诉我成年人的世界没有容易二字",
        "男主的穿搭我直接整套抄",
        "合租那段笑死，这不就是我",
        "30 岁的焦虑谁懂啊",
    ],
    "奇幻": [
        "特效燃炸！预算真的没白花",
        "这个法术设定好新鲜，看了这么多年仙侠终于有新东西了",
        "师徒虐恋看得我一边哭一边拍大腿",
        "世界观太复杂了，得做笔记才能跟上",
        "男主黑化那段绝了，演技爆发",
        "看完想修仙了哈哈哈",
        "这个反派的动机我居然能理解",
        "OST 封神，去搜了一下作曲是大佬",
    ],
    "末世": [
        "看的时候全程攥着拳头，太紧张了",
        "末日题材拍出了新东西，不是单纯打怪",
        "人性的黑暗面展现得淋漓尽致",
        "这个设定好新颖，不是丧尸那套",
        "女主太刚了！看得热血沸腾",
        "每集都要屏住呼吸看完",
        "豆瓣 9 分实至名归",
        "看完睡不着，在想如果是我会怎么办",
    ],
    "武侠": [
        "新派武侠拍出了老味道，导演牛",
        "打戏真的好看，一拳一拳都是实的",
        "男主的剑法帅到没朋友",
        "江湖义气看得我热血沸腾",
        "反派也有反派的魅力",
        "这个版本的武侠终于不是慢动作了",
        "bgm 一响鸡皮疙瘩起来了",
        "女主骑马那段飒疯了",
    ],
}

def category_comments(cat: str) -> list[str]:
    return DRAMA_COMMENTS.get(cat, DRAMA_COMMENTS["都市"])

now = datetime.now(timezone.utc)
count = 0

print(f"Users: {len(users)}, Dramas: {len(dramas)}")

for d in dramas:
    lines = category_comments(d.category or "都市")
    # 每部剧插 8 条评论，随机时间分布在过去 30 天
    for i in range(8):
        user = random.choice(users)
        line = random.choice(lines)
        created = now - timedelta(
            days=random.randint(0, 30),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )
        likes = random.randint(0, 200)
        c = Comment(
            user_id=user.id,
            drama_id=d.id,
            parent_id=None,
            content=line,
            likes_count=likes,
            moderation_status="approved",
            created_at=created,
        )
        db.add(c)
        count += 1

db.commit()
db.close()
print(f"✅ Inserted {count} comments across {len(dramas)} dramas")
