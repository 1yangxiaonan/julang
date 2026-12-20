"""补齐所有剧的 description + cover_url"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sqlalchemy import create_engine, text

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg2://julang:julang@localhost:5432/julang")
engine = create_engine(DATABASE_URL)

# 10 部剧的完整数据
updates = [
    (1, "雾港迷踪", "悬疑",
     "故事发生在一座常年被浓雾笼罩的沿海小城——雾港。三年前，一桩连环失踪案震惊全城，至今未破。刑警队长陈海在追查一起看似普通的交通事故时，发现死者与三年前的失踪者有着千丝万缕的联系。随着调查深入，一个隐藏在雾港深处的黑暗组织逐渐浮出水面…… 每一个线索都指向真相，每一个真相都藏着更大的谎言。",
     "dark foggy coastal city at night, detective silhouette in raincoat, neon police lights reflection on wet streets, mysterious old lighthouse, cinematic thriller atmosphere"),
    (2, "重启人生 1998", "都市",
     "35岁的林晓在一次意外中穿越回了1998年——她18岁高考前的夏天。带着20多年的人生阅历和记忆，她决定重新活一次：考上理想的大学、勇敢追求曾经错过的爱情、阻止那场改变家庭命运的意外。 但命运真的能被改写吗？每一个蝴蝶效应都在悄然发生……",
     "nostalgic 1998 summer, retro Chinese city street, teenage girl in school uniform riding bicycle, golden hour sunlight, vintage bicycles and old buildings, warm coming-of-age atmosphere"),
    (3, "江南烟雨梦", "古装",
     "南宋末年，江南名门沈家遭遇灭门之祸，幼女沈清歌被忠仆救出，隐姓埋名在江湖中长大。十八年后，她习得一身绝世武功，化名混入临安城，只为查清当年真相。 在这里，她遇到了微服私访的皇子赵璟，两人携手揭开了一个牵涉朝堂的惊天阴谋。国仇家恨、儿女情长，她该如何抉择？",
     "ancient Chinese southern water town, misty Jiangnan scenery, traditional hanfu costumes, stone bridges over canals, cherry blossom trees, elegant historical palace drama"),
    (4, "星际求生录", "科幻",
     "公元2157年，人类第一艘深空殖民舰「希望号」在穿越虫洞时遭遇未知能量风暴，舰上3000名幸存者被迫降落在一颗未知行星。 资源匮乏、外星生物虎视眈眈、内部派系纷争不断…… 舰长陆远必须带领船员们在这颗充满敌意的星球上建立新的家园，同时寻找返回地球的方法。 星际求生，每一秒都是生死考验。",
     "massive interstellar spaceship crash-landed on alien planet, strange purple vegetation, twin moons in sky, astronaut in futuristic suit, cinematic sci-fi epic landscape"),
    (5, "校园甜宠日记", "青春",
     "转学生苏念念第一天报到就撞到了全校第一名兼篮球社社长顾星辰——更糟的是，她还把人家的限量版篮球砸烂了！ 为了赔偿，苏念念被迫加入篮球社当后勤，从此开启了鸡飞狗跳的校园生活。 从互看不顺眼到暗生情愫，青春的校园里，那些藏在心底的小心思，终究会被春风吹开。",
     "bright modern Chinese high school campus, cherry blossom trees, students in school uniforms, basketball court golden hour, cute romantic atmosphere, teen coming-of-age"),
    (6, "追光者", "都市",
     "金牌律师周岚在事业巅峰时遭遇合伙人背叛，律所一夜倒闭，背负巨额债务。为了翻身，她不得不接受一个个奇葩的法律援助案件：被欠薪的外卖小哥、遭遇职场性骚扰的女白领、被骗光养老钱的老人…… 在帮助这些普通人的过程中，周岚重新找回了做律师的初心，也遇到了那个一直默默守护她的人。",
     "modern city skyline at blue hour, woman lawyer in sharp suit walking in rain, office building windows glowing, determined expression, urban drama cinematic lighting"),
    (7, "山海奇谭", "古装",
     "传说上古时期，山有山神，海有海若，万物皆有灵。少年阿生天生能看见别人看不见的「灵」，被村民视为异类。 直到有一天，一位云游道士告诉他，他是上古神兽白泽的转世，肩负着守护山海结界的使命。 从此，阿生踏上了一段奇幻旅程：降服作乱的妖物、帮助迷途的神灵、探寻山海经中记载的失落秘境……",
     "ancient Chinese fantasy landscape, towering mountains and misty seas, mythical creatures silhouette, young Taoist priest in traditional robes, ethereal magical atmosphere, xianxia style"),
    (8, "末日求生记", "科幻",
     "2045年，一场突如其来的病毒席卷全球，90%的人类在三个月内变成了丧失理智的「感染者」。 城市沦陷、秩序崩塌，幸存的人类只能躲在废墟中苟延残喘。 前特种兵李睿带着一支小团队，在丧尸横行的末日中寻找传说中未被感染的「净土」。 一路上，他们遇到了形形色色的幸存者，也遭遇了比丧尸更可怕的——人心。",
     "post-apocalyptic ruined city, broken skyscrapers overgrown with plants, survivor with backpack and rifle, dramatic orange sunset, military helicopter silhouette, tense survival atmosphere"),
    (9, "医妃倾城", "古装",
     "现代天才女医生苏瑾意外穿越，成了大周王朝最不受宠的太子妃。原主痴傻被废、满门抄斩的命运即将降临…… 凭借着现代医学知识和过人的胆识，苏瑾在危机四伏的宫廷中步步为营：用针灸救活病危的太后、用药理识破毒计、用医术收服人心。 当那些曾经看不起她的人纷纷跪下时，她才发现，这深宫之中，最可怕的不是敌人，而是…… 那个一直默默守护她的冷面太子。",
     "ancient Chinese imperial palace, elegant woman in hanfu with hairpin, holding acupuncture needles, red lanterns, golden palace interior, dramatic historical lighting, court intrigue atmosphere"),
    (10, "电竞巅峰", "都市",
     "曾经的电竞天才少年叶凡，因为一场被陷害的比赛被迫退役。三年后，他以网吧老板的身份重回赛场——这次，他带领着一支由一群「问题少年」组成的草根战队，向着全国总冠军发起冲击。 战术、配合、心理…… 电竞场上的每一次键盘敲击，都是对梦想的致敬。 这一次，他要把输掉的，全部拿回来！",
     "modern esports arena, gamers in front of multiple monitors, neon blue and purple lighting, keyboard close-up, competitive gaming atmosphere, young concentrated faces"),
]

def main():
    with engine.connect() as conn:
        for drama_id, title, cat, desc, cover_prompt in updates:
            cover_url = f"https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt={cover_prompt.replace(' ', '%20').replace(',', '%2C')}&image_size=portrait_4_3"
            conn.execute(text(
                "UPDATE dramas SET description = :d, cover_url = :c WHERE id = :id"
            ), {"d": desc, "c": cover_url, "id": drama_id})
            print(f"  ✅ {title} (id={drama_id}) — desc {len(desc)}字, cover set")
        conn.commit()
    
    # 验证
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT id, title, description IS NOT NULL, cover_url IS NOT NULL FROM dramas ORDER BY id")).fetchall()
        print(f"\n验证: {len(rows)} 部剧")
        for r in rows:
            print(f"  id={r[0]} {r[1]}: desc={'✅' if r[2] else '❌'}, cover={'✅' if r[3] else '❌'}")

if __name__ == "__main__":
    main()
