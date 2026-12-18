/**
 * 根据剧名 + 分类生成精准的 AI 封面 prompt。
 * 策略：先按剧名关键词提取特征 → 再结合分类 → 最后拼完整 prompt。
 */

// 剧名关键词 → 英文视觉特征（越精准，生成的封面越搭）
const TITLE_KEYWORDS: Array<[RegExp, string]> = [
  // 古装
  [/医妃|神医|女医|毒妃/, "ancient Chinese imperial concubine doctor in traditional hanfu, holding acupuncture needles and medicine pouch"],
  [/皇后|贵妃|后宫|嫔妃|宫斗/, "ancient Chinese palace, beautiful imperial concubine in elegant hanfu, golden phoenix hairpin, red palace background"],
  [/江湖|武林|侠客|剑客|大侠/, "Chinese wuxia warrior in flowing white robes, sword in hand, misty mountains background, ink painting style"],
  [/仙侠|仙|仙门|妖|魔/, "Chinese xianxia immortal cultivation, ethereal glowing robes, sword energy, clouds and mist, mystical glowing runes"],
  [/江南|烟雨|苏州|古镇/, "misty Chinese water town, ancient wooden bridge, willow trees, traditional Jiangnan architecture, ink wash painting"],
  [/山海|神兽|妖怪|妖异/, "ancient Chinese mythology, mysterious mythical beast, dark mountains, glowing eyes, foggy forest"],

  // 悬疑/犯罪
  [/追踪|迷踪|迷雾|谜团|追凶/, "dark foggy city at night, detective silhouette, rain-soaked streets, police lights reflection, mysterious"],
  [/缉凶|法医|破案|探案/, "detective crime scene investigation, forensic science laboratory, dark noir style, magnifying glass, clues"],
  [/谋杀|命案|密室|陷阱/, "claustrophobic locked room, dimly lit, shadowy figure, candle light, mystery thriller atmosphere"],

  // 科幻/末世
  [/星际|宇宙|太空|银河/, "interstellar spacecraft drifting in deep space, nebula background, stars, astronaut silhouette, epic sci-fi"],
  [/末日|末世|求生|僵尸|丧尸/, "post-apocalyptic ruined city, broken skyscrapers, survivor with backpack, orange sunset, desolate wasteland"],
  [/外星人|入侵|三体|异界/, "alien invasion, UFO in sky, glowing alien, dark city with bright lights, sci-fi thriller"],
  [/AI|智能|机器人|赛博/, "cyberpunk neon city, robot android, glowing circuit patterns, holographic displays, futuristic"],

  // 青春/都市
  [/甜宠|蜜|心动|恋爱|告白/, "romantic pink heart, cherry blossoms falling, cute couple silhouette, soft pink and purple gradient"],
  [/校园|青春|毕业|大学|初恋/, "school playground, cherry blossom trees, students in uniforms, sunset sky, youthful nostalgic"],
  [/电竞|游戏|战队|决赛/, "esports arena, glowing monitors, headset, keyboard, cheering crowd, neon blue and purple lights"],
  [/都市|职场|出租|打拼/, "modern city skyline at night, skyscrapers with lights, subway train, rain on window, urban lifestyle"],
  [/创业|逆袭|重生|翻盘/, "man in suit walking up corporate stairs, bright light at top, modern office glass building, hope and ambition"],
  [/宝妈|奶爸|家庭|育儿/, "happy family in cozy apartment, warm living room, sunlight, modern home, parenting love"],
];

// 分类 → 英文风格
const CATEGORY_STYLE: Record<string, string> = {
  "古装": "ancient Chinese historical drama, traditional hanfu costumes, silk textures, cinematic palace lighting",
  "悬疑": "dark noir thriller, moody lighting, shadows, rain-slicked streets, tension and mystery",
  "科幻": "futuristic sci-fi, advanced technology, glowing screens, spaceships, epic cosmic scale",
  "青春": "bright youthful energy, pastel colors, cherry blossoms, hopeful romantic atmosphere",
  "都市": "modern urban lifestyle, neon lights, skyscrapers, subway, city energy",
  "奇幻": "fantasy magic world, glowing runes, mystical creatures, enchanted forest, magical sparkles",
  "末世": "post-apocalyptic wasteland, broken ruins, orange dusk, gritty survival atmosphere",
  "武侠": "Chinese martial arts wuxia, sword fighting, misty mountains, flowing robes, ink painting style",
  "电竞": "professional esports, neon gaming setup, headset, glowing keyboard, competitive arena",
  "甜宠": "sweet romantic comedy, pink hearts, couple silhouette, soft lighting, happy ending vibe",
};

function extractTitleHints(title: string): string {
  for (const [replacement, hint] of TITLE_KEYWORDS) {
    if (replacement.test(title)) return hint;
  }
  return "";
}

export function coverFor(title: string, category?: string | null): string {
  const hint = extractTitleHints(title);
  const style = CATEGORY_STYLE[category || ""] || "cinematic drama poster";
  // 拼完整 prompt：[标题特征] + [风格] + [通用画质词]
  const promptText = hint
    ? `${hint}, ${style}, cinematic movie poster, dramatic lighting, 4K, ultra detailed`
    : `${style}, cinematic movie poster, dramatic lighting, 4K, ultra detailed`;
  const prompt = encodeURIComponent(promptText);
  return `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${prompt}&image_size=portrait_4_3`;
}
