<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { homeApi } from "@/api/misc";
import { useRouter } from "vue-router";

const router = useRouter();
const trending = ref<any[]>([]);
const latest = ref<any[]>([]);
const stats = ref<any>({});
const selectedCat = ref("全部");

const CATEGORIES = ["全部", "都市", "悬疑", "古装", "科幻", "青春", "武侠", "奇幻", "末世"];

function coverFor(title: string, category?: string): string {
  const genreMap: Record<string, string> = {
    "都市": "modern city urban drama poster",
    "悬疑": "mysterious dark thriller detective poster",
    "古装": "ancient chinese costume historical drama poster",
    "科幻": "sci-fi futuristic cosmic space drama poster",
    "青春": "romantic sweet pink romantic comedy poster",
    "武侠": "chinese martial arts wuxia drama poster",
    "奇幻": "fantasy magical xianxia drama poster",
    "末世": "post-apocalyptic survival sci-fi drama poster",
  };
  const genre = genreMap[category || ""] || "cinematic drama poster";
  const prompt = encodeURIComponent(`${title} ${genre}, cinematic lighting, 4K, movie poster style, dark background`);
  return `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${prompt}&image_size=portrait_4_3`;
}

const heroBg = ref("");

onMounted(async () => {
  try {
    const data = await homeApi.get();
    trending.value = data.trending.map((d: any) => ({
      ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
    }));
    latest.value = data.latest.map((d: any) => ({
      ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
    }));
    if (trending.value[0]) heroBg.value = trending.value[0]._aiCover;
    stats.value = data.stats;
  } catch {}
});

const heroDrama = computed(() => trending.value[0]);

function go(id: number) { router.push(`/dramas/${id}`); }
function goCategory(cat: string) {
  if (cat === "全部") router.push("/dramas");
  else router.push({ path: "/dramas", query: { cat } });
}

function scrollRail(el: HTMLElement, dir: number) {
  el.scrollBy({ left: dir * el.clientWidth * 0.8, behavior: "smooth" });
}
</script>

<template>
  <div class="home">
    <!-- ============ HERO ============ -->
    <section class="hero">
      <div v-if="heroBg" class="hero-img-bg"><img :src="heroBg" alt="" /></div>
      <div class="hero-bg-layer"></div>
      <div class="hero-glow g1"></div>
      <div class="hero-glow g2"></div>
      <div class="hero-glow g3"></div>

      <div class="hero-inner">
        <!-- 左栏：标语 + CTA -->
        <div class="hero-col left">
          <div class="hero-badge">
            <span class="badge-dot"></span> Julang Originals · 精选推荐
          </div>
          <h1 class="hero-title">
            <span class="t-line1">短剧，每一刻</span>
            <span class="t-line2">都值得认真看完</span>
          </h1>
          <p class="hero-sub">全网短剧一手掌握 · 高清无广告 · 追剧情不自禁</p>

          <div class="hero-stats">
            <div class="h-stat">
              <div class="h-icon">📺</div>
              <div><div class="h-num">{{ stats.dramas_total ?? 10 }}+</div><div class="h-lbl">精品剧上架</div></div>
            </div>
            <div class="h-divider"></div>
            <div class="h-stat">
              <div class="h-icon">💬</div>
              <div><div class="h-num">{{ stats.comments_24h ?? 0 }}</div><div class="h-lbl">24h 新评论</div></div>
            </div>
            <div class="h-divider"></div>
            <div class="h-stat">
              <div class="h-icon">🎬</div>
              <div><div class="h-num">108P</div><div class="h-lbl">高清画质</div></div>
            </div>
          </div>

          <div class="hero-actions">
            <button class="btn-hero primary" @click="heroDrama && go(heroDrama.id)">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
              立即观看
            </button>
            <button class="btn-hero ghost" @click="router.push('/dramas')">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
              浏览全部
            </button>
          </div>
        </div>

        <!-- 右栏：特色剧集迷你卡 -->
        <div v-if="heroDrama" class="hero-col right" @click="go(heroDrama.id)">
          <div class="mini-card">
            <div class="mini-cover">
              <img :src="heroDrama._aiCover" alt="" />
              <div class="mini-badge">🔥 本周 TOP 1</div>
              <div class="mini-play">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
              </div>
            </div>
            <div class="mini-info">
              <div class="mini-title">{{ heroDrama.title }}</div>
              <div class="mini-meta">
                <span class="mini-cat">{{ heroDrama.category }}</span>
                <span>{{ heroDrama.episodes_count }} 集全</span>
                <span class="mini-hot">🔥 {{ (heroDrama.hot_score || 0).toLocaleString() }}</span>
              </div>
              <div v-if="heroDrama.tags?.length" class="mini-tags">
                <span v-for="t in heroDrama.tags.slice(0,3)" :key="t">{{ t }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="hero-fade"></div>
    </section>

    <!-- ============ 分类快速入口 ============ -->
    <section class="cats-section">
      <div class="cats-inner">
        <div class="cats-label">按分类浏览</div>
        <div class="cats-pills">
          <button
            v-for="cat in CATEGORIES"
            :key="cat"
            class="cat-pill"
            :class="{ active: cat === selectedCat }"
            @click="selectedCat = cat; goCategory(cat)"
          >{{ cat }}</button>
        </div>
      </div>
    </section>

    <!-- ============ 🔥 热度 TOP 5 ============ -->
    <section class="rail-section">
      <div class="rail-header">
        <h2 class="rail-title">
          <span class="rail-emoji">🔥</span> 热度 TOP 5
          <span class="rail-sub">本周最火短剧</span>
        </h2>
        <div class="rail-nav">
          <button class="rail-btn prev" @click="scrollRail(($event.target as HTMLElement).closest('.rail-section')!.querySelector('.rail-scroll') as HTMLElement, -1)">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="m15 18-6-6 6-6"/></svg>
          </button>
          <button class="rail-btn next" @click="scrollRail(($event.target as HTMLElement).closest('.rail-section')!.querySelector('.rail-scroll') as HTMLElement, 1)">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="m9 18 6-6-6-6"/></svg>
          </button>
        </div>
      </div>
      <div class="rail-wrap">
        <div class="rail-scroll">
          <div v-for="(d, i) in trending" :key="d.id" class="card" @click="go(d.id)">
            <div class="rank-badge" :class="'r' + (i + 1)">{{ i + 1 }}</div>
            <div class="cover">
              <img :src="d._aiCover" :alt="d.title" loading="lazy" />
              <div class="cover-overlay">
                <span class="ep-badge">{{ d.episodes_count }} 集</span>
                <span class="hot-badge">🔥 {{ (d.hot_score || 0).toLocaleString() }}</span>
              </div>
              <div class="play-icon">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
              </div>
            </div>
            <div class="card-info">
              <div class="card-title">{{ d.title }}</div>
              <div class="card-meta">
                <span v-if="d.category" class="cat">{{ d.category }}</span>
                <span class="dot">•</span>
                <span>{{ d.episodes_count }}集</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ============ 🆕 最新上架 ============ -->
    <section class="rail-section">
      <div class="rail-header">
        <h2 class="rail-title">
          <span class="rail-emoji">🆕</span> 最新上架
          <span class="rail-sub">刚更新的短剧</span>
        </h2>
        <div class="rail-nav">
          <button class="rail-btn prev" @click="scrollRail(($event.target as HTMLElement).closest('.rail-section')!.querySelector('.rail-scroll') as HTMLElement, -1)">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="m15 18-6-6 6-6"/></svg>
          </button>
          <button class="rail-btn next" @click="scrollRail(($event.target as HTMLElement).closest('.rail-section')!.querySelector('.rail-scroll') as HTMLElement, 1)">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="m9 18 6-6-6-6"/></svg>
          </button>
        </div>
      </div>
      <div class="rail-wrap">
        <div class="rail-scroll">
          <div v-for="d in latest" :key="d.id" class="card" @click="go(d.id)">
            <div class="cover">
              <img :src="d._aiCover" :alt="d.title" loading="lazy" />
              <div class="cover-overlay">
                <span class="ep-badge">{{ d.episodes_count }} 集</span>
                <span class="hot-badge">🔥 {{ (d.hot_score || 0).toLocaleString() }}</span>
              </div>
            </div>
            <div class="card-info">
              <div class="card-title">{{ d.title }}</div>
              <div class="card-meta">
                <span v-if="d.category" class="cat">{{ d.category }}</span>
                <span class="dot">•</span>
                <span>{{ d.episodes_count }}集</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home { padding-bottom: 40px; }

/* ===================== HERO ===================== */
.hero {
  position: relative; overflow: hidden;
  height: 560px;
  margin-bottom: 0;
  isolation: isolate;
}
.hero-img-bg { position: absolute; inset: 0; z-index: -3; overflow: hidden; }
.hero-img-bg img {
  width: 100%; height: 100%; object-fit: cover; object-position: center;
  filter: blur(40px) brightness(0.4) saturate(1.4);
}
.hero-bg-layer {
  position: absolute; inset: 0; z-index: -2;
  background:
    linear-gradient(90deg, rgba(15,16,24,0.88) 0%, rgba(15,16,24,0.55) 30%, rgba(15,16,24,0.25) 60%, rgba(15,16,24,0.55) 100%),
    linear-gradient(180deg, rgba(15,16,24,0.35) 0%, rgba(15,16,24,0.85) 100%);
}
.hero-glow { position: absolute; border-radius: 50%; filter: blur(120px); opacity: 0.5; z-index: -1; animation: float 18s ease-in-out infinite; }
.g1 { width: 500px; height: 500px; background: #FB7299; top: -150px; left: -100px; animation-delay: 0s; }
.g2 { width: 400px; height: 400px; background: #A78BFA; bottom: -100px; right: 20%; animation-delay: -6s; }
.g3 { width: 350px; height: 350px; background: #00d4ff; top: 30%; right: -80px; animation-delay: -12s; opacity: 0.3; }

.hero-inner {
  position: relative; z-index: 2;
  max-width: 1680px; margin: 0 auto; padding: 90px 28px 0;
  display: flex; gap: 80px; align-items: flex-start;
}
.hero-col.left { flex: 1; min-width: 0; padding-top: 28px; }
.hero-col.right { flex-shrink: 0; width: 400px; }

.hero-badge {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 14px; border-radius: 100px;
  background: rgba(251, 114, 153, 0.12); border: 1px solid rgba(251, 114, 153, 0.25);
  font-size: 12px; font-weight: 600; color: #A78BFA; letter-spacing: 1px;
  margin-bottom: 20px; backdrop-filter: blur(8px);
}
.badge-dot { width: 6px; height: 6px; border-radius: 50%; background: #FB7299; animation: pulse-glow 1.8s ease-in-out infinite; }

.hero-title { font-size: clamp(32px, 4.5vw, 52px); font-weight: 800; letter-spacing: -1.5px; line-height: 1.15; margin: 0 0 14px; }
.t-line1 { display: block; color: #fff; }
.t-line2 {
  display: block;
  background: linear-gradient(135deg, #FB7299 0%, #A78BFA 50%, #00D4FF 100%);
  -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.hero-sub { font-size: 16px; color: var(--text-dim); margin: 0 0 28px; max-width: 520px; line-height: 1.8; }

.hero-stats { display: flex; align-items: center; gap: 32px; padding: 20px 0 28px; }
.h-stat { display: flex; align-items: center; gap: 12px; }
.h-icon { font-size: 26px; }
.h-num { font-size: 28px; font-weight: 800; background: var(--primary-grad); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.h-lbl { font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.h-divider { width: 1px; height: 36px; background: var(--border-strong); }

.hero-actions { display: flex; gap: 14px; }
.btn-hero { display: inline-flex; align-items: center; gap: 10px; padding: 14px 28px; border-radius: 12px; font-size: 15px; font-weight: 700; cursor: pointer; border: none; transition: all 0.2s; }
.btn-hero.primary { background: #fff; color: #0a0b12; box-shadow: 0 8px 32px rgba(255,255,255,0.15); }
.btn-hero.primary:hover { transform: translateY(-2px); box-shadow: 0 12px 40px rgba(255,255,255,0.2); }
.btn-hero.ghost { background: rgba(255,255,255,0.08); color: #fff; border: 1px solid var(--border-strong); backdrop-filter: blur(8px); }
.btn-hero.ghost:hover { background: rgba(255,255,255,0.14); }

/* 迷你特色剧卡 */
.mini-card { cursor: pointer; transition: all 0.3s; }
.mini-card:hover { transform: translateY(-6px); }
.mini-cover {
  position: relative; aspect-ratio: 3/4; border-radius: 20px; overflow: hidden;
  box-shadow: 0 24px 56px rgba(251,114,153,0.35), 0 0 0 1px rgba(251,114,153,0.4);
}
.mini-cover img { width: 100%; height: 100%; object-fit: cover; }
.mini-badge {
  position: absolute; top: 12px; left: 12px;
  padding: 5px 12px; border-radius: 100px;
  background: linear-gradient(135deg, #FB7299, #A78BFA); color: #fff;
  font-size: 12px; font-weight: 700;
}
.mini-play {
  position: absolute; inset: 0; display: grid; place-items: center;
  background: rgba(0,0,0,0.25); color: #fff; opacity: 0; transition: opacity 0.25s;
}
.mini-card:hover .mini-play { opacity: 1; }
.mini-play svg { width: 64px; height: 64px; padding: 16px; border-radius: 50%; background: rgba(251,114,153,0.9); box-shadow: 0 10px 36px rgba(251,114,153,0.7); }

.mini-info { padding: 16px 2px 0; }
.mini-title { font-size: 18px; font-weight: 700; color: #fff; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.mini-meta { display: flex; gap: 10px; align-items: center; font-size: 13px; color: var(--text-muted); margin-top: 8px; flex-wrap: wrap; }
.mini-cat { padding: 2px 10px; border-radius: 4px; background: rgba(0,212,255,0.15); color: #00d4ff; font-size: 12px; }
.mini-hot { color: #A78BFA; font-weight: 600; }
.mini-tags { display: flex; gap: 6px; margin-top: 10px; flex-wrap: wrap; }
.mini-tags span { padding: 3px 12px; border-radius: 100px; background: rgba(255,255,255,0.06); color: var(--text-dim); font-size: 12px; }

.hero-fade { position: absolute; bottom: -1px; left: 0; right: 0; height: 100px; background: linear-gradient(to bottom, transparent, #0f1018); z-index: 1; }

/* ===================== 分类入口 ===================== */
.cats-section { background: #0f1018; padding: 18px 0 28px; border-bottom: 1px solid var(--border); }
.cats-inner { max-width: 1680px; margin: 0 auto; padding: 0 28px; display: flex; align-items: center; gap: 24px; }
.cats-label { font-size: 13px; font-weight: 600; color: var(--text-muted); flex-shrink: 0; }
.cats-pills { display: flex; gap: 8px; flex-wrap: wrap; }
.cat-pill {
  padding: 7px 18px; border-radius: 100px;
  background: var(--bg-card); border: 1px solid var(--border);
  color: var(--text-dim); font-size: 13px; font-weight: 500; cursor: pointer;
  transition: all 0.2s;
}
.cat-pill:hover { color: #fff; border-color: rgba(251,114,153,0.4); }
.cat-pill.active {
  background: linear-gradient(135deg, rgba(251,114,153,0.2), rgba(167,139,250,0.2));
  border-color: rgba(251,114,153,0.6); color: #fff;
}

/* ===================== RAIL ===================== */
.rail-section { max-width: 1680px; margin: 0 auto; padding: 40px 28px 0; margin-bottom: 48px; }
.rail-header { display: flex; align-items: flex-end; justify-content: space-between; margin-bottom: 16px; }
.rail-title { display: flex; align-items: baseline; gap: 10px; font-size: 22px; font-weight: 800; color: #fff; }
.rail-emoji { font-size: 20px; }
.rail-sub { font-size: 14px; font-weight: 400; color: var(--text-muted); }

.rail-nav { display: flex; gap: 6px; opacity: 0; transition: opacity 0.2s; }
.rail-section:hover .rail-nav { opacity: 1; }
.rail-btn {
  width: 34px; height: 34px; display: grid; place-items: center;
  border-radius: 50%; border: 1px solid var(--border-strong);
  background: rgba(255,255,255,0.06); color: #fff; cursor: pointer; transition: all 0.2s;
}
.rail-btn:hover { background: rgba(255,255,255,0.14); }

.rail-wrap { position: relative; }
.rail-scroll { display: flex; gap: 14px; overflow-x: auto; padding: 4px 0 16px; scroll-snap-type: x mandatory; }

/* ===================== CARD ===================== */
.card {
  position: relative; flex-shrink: 0; width: 168px;
  cursor: pointer; transition: transform 0.3s cubic-bezier(.2,.9,.3,1);
  scroll-snap-align: start;
}

/* 排名徽章 */
.rank-badge {
  position: absolute; left: -8px; top: -8px; z-index: 4;
  width: 36px; height: 36px; border-radius: 10px;
  display: grid; place-items: center;
  font-size: 18px; font-weight: 900; color: #fff;
  box-shadow: 0 6px 20px rgba(0,0,0,0.5);
  transform: rotate(-6deg);
}
.rank-badge.r1 { background: linear-gradient(135deg, #FB7299, #A78BFA); }
.rank-badge.r2 { background: linear-gradient(135deg, #A78BFA, #00D4FF); }
.rank-badge.r3 { background: linear-gradient(135deg, #FFD66B, #FB7299); }
.rank-badge.r4 { background: linear-gradient(135deg, #6366f1, #A78BFA); transform: rotate(-3deg); }
.rank-badge.r5 { background: linear-gradient(135deg, #34D399, #00D4FF); transform: rotate(-3deg); }

.cover {
  position: relative; aspect-ratio: 3/4; border-radius: 14px; overflow: hidden;
  background: var(--bg-card); box-shadow: 0 4px 16px rgba(0,0,0,0.3);
  transition: all 0.4s cubic-bezier(.2,.9,.3,1);
}
.cover img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s; }

.card:hover { transform: translateY(-6px); }
.card:hover .cover {
  box-shadow: 0 20px 48px rgba(0,0,0,0.5), 0 0 0 2px rgba(251,114,153,0.4), 0 0 48px rgba(251,114,153,0.3);
}
.card:hover .cover img { transform: scale(1.08); }
.card:hover .rank-badge { transform: rotate(0deg) scale(1.1); }

.cover-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(180deg, transparent 40%, rgba(0,0,0,0.75) 100%);
  display: flex; flex-direction: column; justify-content: space-between;
  padding: 10px;
}
.ep-badge {
  align-self: flex-start; padding: 4px 10px; border-radius: 6px;
  background: rgba(0,0,0,0.6); color: #fff;
  font-size: 12px; font-weight: 600; backdrop-filter: blur(6px);
}
.hot-badge {
  align-self: flex-end; padding: 4px 10px; border-radius: 6px;
  background: rgba(0,0,0,0.55); color: #A78BFA;
  font-size: 12px; font-weight: 700; backdrop-filter: blur(6px);
}
.play-icon {
  position: absolute; inset: 0; display: grid; place-items: center;
  opacity: 0; transform: scale(0.8); transition: all 0.3s;
  background: rgba(0,0,0,0.25); color: #fff;
}
.card:hover .play-icon { opacity: 1; transform: scale(1); }
.play-icon svg { width: 44px; height: 44px; padding: 10px; border-radius: 50%; background: rgba(251,114,153,0.85); box-shadow: 0 8px 24px rgba(251,114,153,0.5); }

.card-info { padding: 12px 2px 0; }
.card-title { font-size: 16px; font-weight: 700; color: #fff; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; transition: color 0.2s; }
.card:hover .card-title { color: #FB7299; }
.card-meta { display: flex; gap: 8px; align-items: center; font-size: 13px; color: var(--text-muted); margin-top: 4px; }
.card-meta .dot { color: var(--border-strong); }
.card-meta .cat { padding: 2px 10px; border-radius: 4px; background: rgba(0,212,255,0.12); color: #00d4ff; font-size: 12px; }

@media (max-width: 900px) {
  .hero { height: auto; padding-bottom: 40px; }
  .hero-inner { flex-direction: column; gap: 24px; padding-top: 70px; }
  .hero-col.right { width: 100%; max-width: 280px; }
  .cats-inner { flex-direction: column; align-items: flex-start; gap: 12px; }
}
@media (max-width: 600px) {
  .hero-inner { padding: 70px 20px 0; }
  .cats-inner { padding: 0 20px; }
  .rail-section { padding: 28px 20px 0; }
  .card { width: 140px; }
}
</style>
