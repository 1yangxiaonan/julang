<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { dramasApi } from "@/api/dramas";

const router = useRouter();
const list = ref<any[]>([]);
const loading = ref(true);
const keyword = ref("");
const activeCat = ref<string>("全部");
const categories = ["全部", "都市", "悬疑", "古装", "科幻", "甜宠", "武侠"];

function coverFor(title: string, category?: string): string {
  const genreMap: Record<string, string> = {
    "都市": "modern city urban drama poster",
    "悬疑": "dark thriller detective poster",
    "古装": "ancient chinese costume poster",
    "科幻": "sci-fi cosmic futuristic poster",
    "甜宠": "romantic sweet pink poster",
    "武侠": "chinese martial arts wuxia poster",
  };
  const genre = genreMap[category || ""] || "cinematic drama poster";
  const prompt = encodeURIComponent(`${title} ${genre}, cinematic movie poster, dark moody, 4K`);
  return `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${prompt}&image_size=portrait_4_3`;
}

onMounted(async () => {
  try {
    const raw = await dramasApi.list({ limit: 50 });
    list.value = raw.map((d: any) => ({ ...d, _aiCover: d.cover_url || coverFor(d.title, d.category) }));
  } catch {}
  loading.value = false;
});

const filtered = () => {
  let arr = list.value;
  if (activeCat.value !== "全部") arr = arr.filter(d => d.category === activeCat.value);
  if (keyword.value.trim()) {
    const kw = keyword.value.trim().toLowerCase();
    arr = arr.filter(d => d.title.toLowerCase().includes(kw));
  }
  return arr;
};

function go(id: number) { router.push(`/dramas/${id}`); }
</script>

<template>
  <div class="list-page">
    <div class="page-hero">
      <h1 class="page-title">🎬 全部剧集</h1>
      <p class="page-sub">精选短剧，按类型浏览你喜欢的故事</p>
      <div class="filters">
        <div class="search">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input v-model="keyword" type="text" placeholder="搜索剧名…" />
        </div>
        <div class="cats">
          <button
            v-for="c in categories"
            :key="c"
            :class="{ active: activeCat === c }"
            @click="activeCat = c"
          >{{ c }}</button>
        </div>
      </div>
    </div>

    <div v-if="loading" class="loading">加载中…</div>
    <div v-else-if="filtered().length === 0" class="empty">暂时没有匹配的剧集</div>

    <div v-else class="grid">
      <div v-for="d in filtered()" :key="d.id" class="card" @click="go(d.id)">
        <div class="cover">
          <img :src="d._aiCover" :alt="d.title" loading="lazy" />
          <div class="cover-overlay">
            <span class="badge">{{ d.episodes_count }} 集</span>
            <span class="hot">🔥 {{ (d.hot_score || 0).toLocaleString() }}</span>
          </div>
          <div class="play-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
          </div>
        </div>
        <div class="info">
          <div class="title">{{ d.title }}</div>
          <div class="meta">
            <span v-if="d.category" class="cat">{{ d.category }}</span>
            <span class="sep">•</span>
            <span>{{ d.episodes_count }}集</span>
          </div>
          <div v-if="d.description" class="desc">{{ d.description.slice(0, 50) }}…</div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.list-page { max-width: 1400px; margin: 0 auto; padding: 80px 36px 40px; }

.page-hero { margin-bottom: 32px; }
.page-title {
  font-size: clamp(28px, 4vw, 40px); font-weight: 900; color: #fff;
  letter-spacing: -1px; margin: 0 0 8px;
}
.page-sub { color: var(--text-muted); font-size: 14px; margin: 0 0 24px; }

.filters {
  display: flex; gap: 16px; flex-wrap: wrap; align-items: center;
}
.search {
  display: flex; align-items: center; gap: 8px;
  padding: 10px 16px; border-radius: 12px;
  background: var(--bg-card); border: 1px solid var(--border);
  width: 320px; transition: all 0.2s;
  color: var(--text-muted);
}
.search:focus-within { border-color: rgba(251,114,153,0.4); color: #fff; }
.search input {
  flex: 1; background: transparent; border: none; outline: none;
  color: var(--text); font-size: 14px;
}
.cats { display: flex; gap: 8px; flex-wrap: wrap; }
.cats button {
  padding: 8px 16px; border-radius: 100px;
  background: var(--bg-card); border: 1px solid var(--border);
  color: var(--text-dim); font-size: 13px; font-weight: 500;
  cursor: pointer; transition: all 0.2s;
}
.cats button:hover { border-color: var(--border-strong); color: #fff; }
.cats button.active {
  background: var(--primary-grad); color: #fff; border-color: transparent;
  box-shadow: 0 4px 16px var(--primary-glow);
}

.loading, .empty { padding: 80px; text-align: center; color: var(--text-muted); }

.grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 20px;
}
.card {
  cursor: pointer; transition: all 0.3s cubic-bezier(.2,.9,.3,1);
  background: var(--bg-card); border-radius: 14px; overflow: hidden;
  border: 1px solid transparent;
}
.card:hover { transform: translateY(-6px) scale(1.02); border-color: rgba(251,114,153,0.3); box-shadow: 0 16px 40px rgba(0,0,0,0.4), 0 0 0 2px rgba(251,114,153,0.2), 0 0 32px rgba(251,114,153,0.15); }
.cover { position: relative; aspect-ratio: 3/4; overflow: hidden; background: var(--bg-hover); }
.cover img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s cubic-bezier(.2,.9,.3,1); }
.card:hover .cover img { transform: scale(1.08); }

.cover-overlay {
  position: absolute; inset: 0; display: flex; justify-content: space-between;
  padding: 10px; background: linear-gradient(180deg, transparent 40%, rgba(0,0,0,0.7));
}
.badge, .hot {
  padding: 3px 8px; border-radius: 6px; font-size: 11px; font-weight: 600;
  backdrop-filter: blur(6px);
}
.badge { align-self: flex-end; background: rgba(0,0,0,0.6); color: #fff; }
.hot { background: rgba(0,0,0,0.55); color: #A78BFA; }

.play-icon {
  position: absolute; inset: 0; display: grid; place-items: center;
  opacity: 0; transition: all 0.3s;
}
.card:hover .play-icon { opacity: 1; }
.play-icon svg {
  width: 48px; height: 48px; padding: 12px;
  border-radius: 50%;
  background: rgba(251,114,153,0.85); color: #fff;
  box-shadow: 0 8px 24px rgba(251,114,153,0.5);
}

.info { padding: 14px 16px 16px; }
.title { font-size: 15px; font-weight: 700; color: #fff; margin-bottom: 6px; transition: color 0.2s; }
.card:hover .title { color: var(--primary); }
.meta { display: flex; gap: 6px; font-size: 12px; color: var(--text-muted); margin-bottom: 4px; }
.cat { padding: 1px 8px; border-radius: 4px; background: rgba(0,212,255,0.12); color: #00d4ff; }
.sep { color: var(--border-strong); }
.desc { font-size: 12px; color: var(--text-muted); line-height: 1.5; }

@media (max-width: 768px) {
  .list-page { padding: 80px 20px 40px; }
  .grid { grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; }
}
</style>
