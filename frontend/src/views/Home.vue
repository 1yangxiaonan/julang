<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { homeApi } from "@/api/misc";
import { useRouter } from "vue-router";
import { coverFor } from "@/utils/image";

const router = useRouter();
const trending = ref<any[]>([]);
const latest = ref<any[]>([]);
const buzzDramas = ref<any[]>([]);
const categoryRows = ref<Record<string, any[]>>({});
const recentComments = ref<any[]>([]);
const activeUsers = ref<any[]>([]);
const stats = ref<any>({});
const selectedCat = ref("全部");

const CATEGORIES = ["全部", "都市", "悬疑", "古装", "科幻", "青春", "武侠", "奇幻", "末世"];

const heroBg = ref("");

onMounted(async () => {
  try {
    const data: any = await homeApi.get();
    trending.value = (data.trending || []).map((d: any) => ({
      ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
    }));
    latest.value = (data.latest || []).map((d: any) => ({
      ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
    }));
    buzzDramas.value = (data.buzz_dramas || []).map((d: any) => ({
      ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
    }));
    // category rows
    const cr: Record<string, any[]> = {};
    for (const [k, v] of Object.entries(data.category_rows || {})) {
      cr[k] = (v as any[]).map((d: any) => ({
        ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
      }));
    }
    categoryRows.value = cr;
    recentComments.value = data.recent_comments || [];
    activeUsers.value = data.active_users || [];
    if (trending.value[0]) heroBg.value = trending.value[0]._aiCover;
    stats.value = data.stats || {};
  } catch (e) {
    console.error("[Home] failed:", e);
  }
});

const heroDrama = computed(() => trending.value[0]);

function go(id: number) { router.push(`/dramas/${id}`); }
function goUser(id: number) { router.push(`/user/${id}`); }
function goCategory(cat: string) {
  if (cat === "全部") router.push("/dramas");
  else router.push({ path: "/dramas", query: { cat } });
}

function scrollRail(el: HTMLElement, dir: number) {
  el.scrollBy({ left: dir * el.clientWidth * 0.8, behavior: "smooth" });
}

function timeAgo(iso: string) {
  if (!iso) return "";
  const diff = Date.now() - new Date(iso).getTime();
  const m = Math.floor(diff / 60000);
  if (m < 1) return "刚刚";
  if (m < 60) return `${m} 分钟前`;
  const h = Math.floor(m / 60);
  if (h < 24) return `${h} 小时前`;
  const d = Math.floor(h / 24);
  if (d < 7) return `${d} 天前`;
  return new Date(iso).toLocaleDateString("zh-CN");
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
              <div class="h-icon">🎭</div>
              <div><div class="h-num">{{ stats.users_total ?? 2 }}</div><div class="h-lbl">剧友活跃</div></div>
            </div>
            <div class="h-divider"></div>
            <div class="h-stat">
              <div class="h-icon">💬</div>
              <div><div class="h-num">{{ stats.comments_24h ?? 0 }}</div><div class="h-lbl">24h 新评论</div></div>
            </div>
          </div>

          <div class="hero-actions">
            <button class="btn-hero primary" @click="heroDrama ? go(heroDrama.id) : router.push('/dramas/9')">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
              立即观看
            </button>
            <button class="btn-hero ghost" @click="router.push('/dramas')">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
              浏览全部
            </button>
          </div>
        </div>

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

    <!-- ============ 🔥 热度 TOP 10 ============ -->
    <section class="rail-section">
      <div class="rail-header">
        <h2 class="rail-title">
          <span class="rail-emoji">🔥</span> 热度 TOP 10
          <span class="rail-sub">本周最火短剧</span>
        </h2>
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

    <!-- ============ 💬 高评热剧 ============ -->
    <section v-if="buzzDramas.length > 0" class="buzz-section">
      <div class="buzz-inner">
        <div class="buzz-header">
          <h2 class="buzz-title">
            <span class="buzz-emoji">💬</span> 高评热剧
            <span class="buzz-sub">剧友讨论最多</span>
          </h2>
        </div>
        <div class="buzz-grid">
          <div
            v-for="d in buzzDramas"
            :key="d.id"
            class="buzz-card"
            @click="go(d.id)"
          >
            <div class="buzz-cover">
              <img :src="d._aiCover" :alt="d.title" loading="lazy" />
              <div class="buzz-tag">{{ d.category }}</div>
            </div>
            <div class="buzz-info">
              <div class="buzz-title-txt">{{ d.title }}</div>
              <div class="buzz-meta">
                <span class="buzz-hot">🔥 {{ (d.hot_score || 0).toLocaleString() }}</span>
                <span class="buzz-dot">·</span>
                <span class="buzz-comments">{{ d.comments_count ?? 0 }} 条评论</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ============ 🎭 分类精选 ============ -->
    <section
      v-for="(items, cat) in categoryRows"
      :key="cat"
      class="rail-section"
    >
      <div class="rail-header">
        <h2 class="rail-title">
          <span class="rail-emoji">
            {{ cat === "古装" ? "🏯" : cat === "都市" ? "🏙️" : cat === "科幻" ? "🚀" : cat === "悬疑" ? "🔍" : "✨" }}
          </span>
          {{ cat }}精选
          <span class="rail-sub">热门{{ cat }}</span>
        </h2>
        <div class="rail-nav">
          <button class="rail-btn prev" @click="(($event.target as HTMLElement).closest('.rail-section')!.querySelector('.rail-scroll') as HTMLElement)?.scrollBy({ left: -300, behavior: 'smooth' })">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="m15 18-6-6 6-6"/></svg>
          </button>
          <button class="rail-btn next" @click="(($event.target as HTMLElement).closest('.rail-section')!.querySelector('.rail-scroll') as HTMLElement)?.scrollBy({ left: 300, behavior: 'smooth' })">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="m9 18 6-6-6-6"/></svg>
          </button>
        </div>
      </div>
      <div class="rail-wrap">
        <div class="rail-scroll">
          <div v-for="d in items" :key="d.id" class="card" @click="go(d.id)">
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
                <span class="cat">{{ d.category }}</span>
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

    <!-- ============ 社区动态 + 活跃剧友 ============ -->
    <section v-if="recentComments.length > 0 || activeUsers.length > 0" class="community-section">
      <div class="community-inner">
        <!-- 左：社区动态 -->
        <div v-if="recentComments.length > 0" class="community-col feed-col">
          <h2 class="community-title">
            <span class="community-emoji">💬</span> 社区动态
            <span class="community-sub">剧友们正在聊</span>
          </h2>
          <div class="feed-list">
            <div v-for="c in recentComments" :key="c.id" class="feed-item">
              <div class="feed-cover" @click="go(c.drama_id)">
                <img v-if="c.drama_cover" :src="c.drama_cover" :alt="c.drama_title" loading="lazy" />
                <div v-else class="feed-cover-fb">🎬</div>
              </div>
              <div class="feed-body">
                <div class="feed-head">
                  <span class="feed-user" @click="goUser(c.user_id)">{{ c.user_nickname }}</span>
                  <span class="feed-action">评了</span>
                  <span class="feed-drama" @click="go(c.drama_id)">《{{ c.drama_title }}》</span>
                  <span class="feed-time">{{ timeAgo(c.created_at) }}</span>
                </div>
                <div class="feed-content">"{{ c.content }}"</div>
                <div class="feed-foot">
                  <span>❤️ {{ c.likes_count }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 右：活跃剧友 -->
        <div v-if="activeUsers.length > 0" class="community-col users-col">
          <h2 class="community-title">
            <span class="community-emoji">🏆</span> 活跃剧友
            <span class="community-sub">本周评论最多</span>
          </h2>
          <div class="users-list">
            <div
              v-for="(u, i) in activeUsers"
              :key="u.id"
              class="user-item"
              @click="goUser(u.id)"
            >
              <div class="user-rank">{{ i + 1 }}</div>
              <div class="user-avatar">{{ u.nickname?.charAt(0)?.toUpperCase() || "?" }}</div>
              <div class="user-info">
                <div class="user-name">{{ u.nickname }}</div>
                <div class="user-sub">{{ u.comments_count }} 条评论</div>
              </div>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="user-arrow"><path d="m9 18 6-6-6-6"/></svg>
            </div>
          </div>

          <!-- 活跃剧友下再加个标语卡 -->
          <div class="community-card">
            <div class="cc-emoji">🎬</div>
            <div class="cc-title">加入巨浪社区</div>
            <div class="cc-desc">和 {{ stats.users_total || 0 }} 位剧友一起追好剧、发好评</div>
            <button class="cc-btn" @click="router.push('/register')">立即加入</button>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home { padding-bottom: 60px; }

/* ===================== HERO ===================== */
.hero {
  position: relative; overflow: hidden;
  height: 560px; margin-bottom: 0; isolation: isolate;
}
.hero-img-bg { position: absolute; inset: 0; z-index: -3; overflow: hidden; }
.hero-img-bg img { width: 100%; height: 100%; object-fit: cover; object-position: center; filter: blur(40px) brightness(0.4) saturate(1.4); }
.hero-bg-layer { position: absolute; inset: 0; z-index: -2;
  background: linear-gradient(90deg, rgba(15,16,24,0.88) 0%, rgba(15,16,24,0.55) 30%, rgba(15,16,24,0.25) 60%, rgba(15,16,24,0.55) 100%),
              linear-gradient(180deg, rgba(15,16,24,0.35) 0%, rgba(15,16,24,0.85) 100%); }
.hero-glow { position: absolute; border-radius: 50%; filter: blur(120px); opacity: 0.5; z-index: -1; animation: float 18s ease-in-out infinite; }
.g1 { width: 500px; height: 500px; background: #FB7299; top: -150px; left: -100px; }
.g2 { width: 400px; height: 400px; background: #A78BFA; bottom: -100px; right: 20%; animation-delay: -6s; }
.g3 { width: 350px; height: 350px; background: #00d4ff; top: 30%; right: -80px; animation-delay: -12s; opacity: 0.3; }

.hero-inner { position: relative; z-index: 2; max-width: 1680px; margin: 0 auto; padding: 90px 28px 0; display: flex; gap: 80px; align-items: flex-start; }
.hero-col.left { flex: 1; min-width: 0; padding-top: 28px; }
.hero-col.right { flex-shrink: 0; width: 400px; }

.hero-badge { display: inline-flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 100px;
  background: rgba(251, 114, 153, 0.12); border: 1px solid rgba(251, 114, 153, 0.25);
  font-size: 12px; font-weight: 600; color: #A78BFA; letter-spacing: 1px; margin-bottom: 20px; backdrop-filter: blur(8px); }
.badge-dot { width: 6px; height: 6px; border-radius: 50%; background: #FB7299; animation: pulse-glow 1.8s ease-in-out infinite; }

.hero-title { font-size: clamp(32px, 4.5vw, 52px); font-weight: 800; letter-spacing: -1.5px; line-height: 1.15; margin: 0 0 14px; }
.t-line1 { display: block; color: #fff; }
.t-line2 { display: block; background: linear-gradient(135deg, #FB7299 0%, #A78BFA 50%, #00D4FF 100%); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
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

.mini-card { cursor: pointer; transition: all 0.3s; }
.mini-card:hover { transform: translateY(-6px); }
.mini-cover { position: relative; aspect-ratio: 3/4; border-radius: 20px; overflow: hidden; box-shadow: 0 24px 56px rgba(251,114,153,0.35), 0 0 0 1px rgba(251,114,153,0.4); }
.mini-cover img { width: 100%; height: 100%; object-fit: cover; }
.mini-badge { position: absolute; top: 12px; left: 12px; padding: 5px 12px; border-radius: 100px; background: linear-gradient(135deg, #FB7299, #A78BFA); color: #fff; font-size: 12px; font-weight: 700; }
.mini-play { position: absolute; inset: 0; display: grid; place-items: center; background: rgba(0,0,0,0.25); color: #fff; opacity: 0; transition: opacity 0.25s; }
.mini-card:hover .mini-play { opacity: 1; }
.mini-play svg { width: 64px; height: 64px; padding: 16px; border-radius: 50%; background: rgba(251,114,153,0.9); box-shadow: 0 10px 36px rgba(251,114,153,0.7); }
.mini-info { padding: 16px 2px 0; }
.mini-title { font-size: 18px; font-weight: 700; color: #fff; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.mini-meta { display: flex; gap: 10px; align-items: center; font-size: 13px; color: var(--text-muted); margin-top: 8px; flex-wrap: wrap; }
.mini-cat { padding: 2px 10px; border-radius: 4px; background: rgba(0,212,255,0.15); color: #00d4ff; font-size: 12px; }
.mini-hot { color: #A78BFA; font-weight: 600; }
.hero-fade { position: absolute; bottom: -1px; left: 0; right: 0; height: 100px; background: linear-gradient(to bottom, transparent, #0f1018); z-index: 1; }

/* ===================== 分类 ===================== */
.cats-section { background: #0f1018; padding: 18px 0 28px; border-bottom: 1px solid var(--border); }
.cats-inner { max-width: 1680px; margin: 0 auto; padding: 0 28px; display: flex; align-items: center; gap: 24px; }
.cats-label { font-size: 13px; font-weight: 600; color: var(--text-muted); flex-shrink: 0; }
.cats-pills { display: flex; gap: 8px; flex-wrap: wrap; }
.cat-pill { padding: 7px 18px; border-radius: 100px; background: var(--bg-card); border: 1px solid var(--border); color: var(--text-dim); font-size: 13px; font-weight: 500; cursor: pointer; transition: all 0.2s; }
.cat-pill:hover { color: #fff; border-color: rgba(251,114,153,0.4); }
.cat-pill.active { background: linear-gradient(135deg, rgba(251,114,153,0.2), rgba(167,139,250,0.2)); border-color: rgba(251,114,153,0.6); color: #fff; }

/* ===================== RAIL (复用) ===================== */
.rail-section { max-width: 1680px; margin: 0 auto; padding: 40px 28px 0; margin-bottom: 40px; }
.rail-header { display: flex; align-items: flex-end; justify-content: space-between; margin-bottom: 16px; }
.rail-title { display: flex; align-items: baseline; gap: 10px; font-size: 22px; font-weight: 800; color: #fff; }
.rail-emoji { font-size: 20px; }
.rail-sub { font-size: 14px; font-weight: 400; color: var(--text-muted); }
.rail-nav { display: flex; gap: 6px; opacity: 0; transition: opacity 0.2s; }
.rail-section:hover .rail-nav { opacity: 1; }
.rail-btn { width: 34px; height: 34px; display: grid; place-items: center; border-radius: 50%; border: 1px solid var(--border-strong); background: rgba(255,255,255,0.06); color: #fff; cursor: pointer; transition: all 0.2s; }
.rail-btn:hover { background: rgba(255,255,255,0.14); }
.rail-wrap { position: relative; }
.rail-scroll { display: flex; gap: 14px; overflow-x: auto; padding: 4px 0 16px; scroll-snap-type: x mandatory; }

.card { position: relative; flex-shrink: 0; width: 168px; cursor: pointer; transition: transform 0.3s cubic-bezier(.2,.9,.3,1); scroll-snap-align: start; }
.rank-badge { position: absolute; left: -8px; top: -8px; z-index: 4; width: 36px; height: 36px; border-radius: 10px; display: grid; place-items: center; font-size: 18px; font-weight: 900; color: #fff; box-shadow: 0 6px 20px rgba(0,0,0,0.5); transform: rotate(-6deg); }
.rank-badge.r1 { background: linear-gradient(135deg, #FB7299, #A78BFA); }
.rank-badge.r2 { background: linear-gradient(135deg, #A78BFA, #00D4FF); }
.rank-badge.r3 { background: linear-gradient(135deg, #FFD66B, #FB7299); }
.rank-badge.r4 { background: linear-gradient(135deg, #6366f1, #A78BFA); transform: rotate(-3deg); }
.rank-badge.r5 { background: linear-gradient(135deg, #34D399, #00D4FF); transform: rotate(-3deg); }
.cover { position: relative; aspect-ratio: 3/4; border-radius: 14px; overflow: hidden; background: var(--bg-card); box-shadow: 0 4px 16px rgba(0,0,0,0.3); transition: all 0.4s cubic-bezier(.2,.9,.3,1); }
.cover img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s; }
.card:hover { transform: translateY(-6px); }
.card:hover .cover { box-shadow: 0 20px 48px rgba(0,0,0,0.5), 0 0 0 2px rgba(251,114,153,0.4), 0 0 48px rgba(251,114,153,0.3); }
.card:hover .cover img { transform: scale(1.08); }
.cover-overlay { position: absolute; inset: 0; background: linear-gradient(180deg, transparent 40%, rgba(0,0,0,0.75) 100%); display: flex; flex-direction: column; justify-content: space-between; padding: 10px; }
.ep-badge { align-self: flex-start; padding: 4px 10px; border-radius: 6px; background: rgba(0,0,0,0.6); color: #fff; font-size: 12px; font-weight: 600; backdrop-filter: blur(6px); }
.hot-badge { align-self: flex-end; padding: 4px 10px; border-radius: 6px; background: rgba(0,0,0,0.55); color: #A78BFA; font-size: 12px; font-weight: 700; backdrop-filter: blur(6px); }
.play-icon { position: absolute; inset: 0; display: grid; place-items: center; opacity: 0; transform: scale(0.8); transition: all 0.3s; background: rgba(0,0,0,0.25); color: #fff; }
.card:hover .play-icon { opacity: 1; transform: scale(1); }
.play-icon svg { width: 44px; height: 44px; padding: 10px; border-radius: 50%; background: rgba(251,114,153,0.85); box-shadow: 0 8px 24px rgba(251,114,153,0.5); }
.card-info { padding: 12px 2px 0; }
.card-title { font-size: 16px; font-weight: 700; color: #fff; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; transition: color 0.2s; }
.card:hover .card-title { color: #FB7299; }
.card-meta { display: flex; gap: 8px; align-items: center; font-size: 13px; color: var(--text-muted); margin-top: 4px; }
.card-meta .dot { color: var(--border-strong); }
.card-meta .cat { padding: 2px 10px; border-radius: 4px; background: rgba(0,212,255,0.12); color: #00d4ff; font-size: 12px; }

/* ===================== BUZZ (高评热剧) ===================== */
.buzz-section { background: linear-gradient(135deg, rgba(251,114,153,0.08) 0%, rgba(167,139,250,0.08) 100%); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); padding: 40px 0; }
.buzz-inner { max-width: 1680px; margin: 0 auto; padding: 0 28px; }
.buzz-header { margin-bottom: 20px; }
.buzz-title { display: flex; align-items: baseline; gap: 10px; font-size: 22px; font-weight: 800; color: #fff; }
.buzz-emoji { font-size: 22px; }
.buzz-sub { font-size: 14px; font-weight: 400; color: var(--text-muted); }
.buzz-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.buzz-card { display: flex; gap: 14px; padding: 14px; background: rgba(20,23,31,0.8); border: 1px solid var(--border); border-radius: 14px; cursor: pointer; transition: all 0.25s; }
.buzz-card:hover { border-color: rgba(251,114,153,0.5); transform: translateY(-3px); }
.buzz-cover { width: 80px; height: 108px; border-radius: 10px; overflow: hidden; position: relative; flex-shrink: 0; background: #1a1e2b; }
.buzz-cover img { width: 100%; height: 100%; object-fit: cover; }
.buzz-tag { position: absolute; top: 4px; left: 4px; padding: 2px 8px; border-radius: 4px; background: rgba(0,0,0,0.7); color: #00d4ff; font-size: 11px; font-weight: 600; }
.buzz-info { flex: 1; min-width: 0; display: flex; flex-direction: column; justify-content: center; }
.buzz-title-txt { font-size: 15px; font-weight: 700; color: #fff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.buzz-meta { font-size: 12px; color: var(--text-muted); margin-top: 6px; display: flex; gap: 6px; align-items: center; }
.buzz-hot { color: #A78BFA; font-weight: 600; }
.buzz-dot { color: var(--border-strong); }
.buzz-comments { color: var(--text-dim); }

/* ===================== COMMUNITY ===================== */
.community-section { background: #0a0b12; padding: 48px 0 56px; }
.community-inner { max-width: 1680px; margin: 0 auto; padding: 0 28px; display: grid; grid-template-columns: 1.6fr 1fr; gap: 32px; }

.community-title { display: flex; align-items: baseline; gap: 10px; font-size: 20px; font-weight: 800; color: #fff; margin: 0 0 16px; }
.community-emoji { font-size: 22px; }
.community-sub { font-size: 13px; font-weight: 400; color: var(--text-muted); }

.feed-list { display: flex; flex-direction: column; gap: 10px; }
.feed-item { display: flex; gap: 12px; padding: 12px; background: var(--bg-card); border: 1px solid var(--border); border-radius: 12px; transition: border-color 0.2s; }
.feed-item:hover { border-color: rgba(251,114,153,0.3); }
.feed-cover { width: 56px; height: 75px; border-radius: 8px; overflow: hidden; flex-shrink: 0; cursor: pointer; background: #1a1e2b; }
.feed-cover img { width: 100%; height: 100%; object-fit: cover; }
.feed-cover-fb { width: 100%; height: 100%; display: grid; place-items: center; font-size: 22px; }
.feed-body { flex: 1; min-width: 0; }
.feed-head { font-size: 13px; color: var(--text-muted); margin-bottom: 6px; display: flex; flex-wrap: wrap; align-items: center; gap: 4px; }
.feed-user { color: #FB7299; font-weight: 600; cursor: pointer; }
.feed-user:hover { text-decoration: underline; }
.feed-action { color: var(--text-dim); }
.feed-drama { color: #A78BFA; font-weight: 500; cursor: pointer; }
.feed-drama:hover { color: #FB7299; }
.feed-time { margin-left: auto; color: var(--text-muted); font-size: 12px; flex-shrink: 0; }
.feed-content { font-size: 14px; color: var(--text-dim); line-height: 1.5; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.feed-foot { margin-top: 4px; font-size: 12px; color: var(--text-muted); }

/* 用户排行 */
.users-list { display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }
.user-item { display: flex; align-items: center; gap: 12px; padding: 12px 14px; background: var(--bg-card); border: 1px solid var(--border); border-radius: 12px; cursor: pointer; transition: all 0.2s; }
.user-item:hover { border-color: rgba(251,114,153,0.4); transform: translateX(4px); }
.user-rank { width: 26px; height: 26px; border-radius: 8px; background: linear-gradient(135deg, #FB7299, #A78BFA); color: #fff; font-size: 14px; font-weight: 800; display: grid; place-items: center; flex-shrink: 0; }
.user-avatar { width: 42px; height: 42px; border-radius: 50%; background: linear-gradient(135deg, #FB7299, #A78BFA); color: #fff; font-size: 16px; font-weight: 700; display: grid; place-items: center; flex-shrink: 0; }
.user-info { flex: 1; min-width: 0; }
.user-name { font-size: 14px; font-weight: 700; color: #fff; }
.user-sub { font-size: 12px; color: var(--text-muted); }
.user-arrow { color: var(--text-muted); flex-shrink: 0; }

.community-card { padding: 20px; background: linear-gradient(135deg, rgba(251,114,153,0.15), rgba(167,139,250,0.15)); border: 1px solid rgba(251,114,153,0.3); border-radius: 14px; text-align: center; }
.cc-emoji { font-size: 32px; margin-bottom: 8px; }
.cc-title { font-size: 16px; font-weight: 700; color: #fff; margin-bottom: 4px; }
.cc-desc { font-size: 13px; color: var(--text-muted); margin-bottom: 14px; line-height: 1.5; }
.cc-btn { padding: 9px 24px; border-radius: 20px; border: none; background: linear-gradient(135deg, #FB7299, #A78BFA); color: #fff; font-size: 13px; font-weight: 700; cursor: pointer; transition: transform 0.2s; }
.cc-btn:hover { transform: translateY(-2px); }

/* ===================== RESPONSIVE ===================== */
@media (max-width: 1200px) {
  .buzz-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 900px) {
  .hero { height: auto; padding-bottom: 40px; }
  .hero-inner { flex-direction: column; gap: 24px; padding-top: 70px; }
  .hero-col.right { width: 100%; max-width: 280px; }
  .cats-inner { flex-direction: column; align-items: flex-start; gap: 12px; }
  .community-inner { grid-template-columns: 1fr; }
  .buzz-grid { grid-template-columns: 1fr; }
}
@media (max-width: 600px) {
  .hero-inner { padding: 70px 20px 0; }
  .cats-inner { padding: 0 20px; }
  .rail-section { padding: 28px 20px 0; }
  .card { width: 140px; }
}
</style>
