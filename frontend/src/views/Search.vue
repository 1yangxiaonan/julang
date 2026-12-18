<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { searchApi } from "@/api/profile";

const route = useRoute();
const router = useRouter();
const keyword = ref(String(route.query.q || ""));
const results = ref<any[]>([]);
const loading = ref(false);
const total = ref(0);

function coverFor(title: string, category?: string): string {
  const genreMap: Record<string, string> = {
    "都市": "modern city urban drama", "悬疑": "dark mysterious thriller",
    "古装": "ancient chinese costume", "科幻": "sci-fi cosmic futuristic",
    "甜宠": "romantic sweet pink", "武侠": "chinese martial arts wuxia",
  };
  const genre = genreMap[category || ""] || "cinematic drama";
  const prompt = encodeURIComponent(`${title} ${genre}, cinematic movie poster, dark moody lighting, 4K`);
  return `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${prompt}&image_size=portrait_4_3`;
}

async function doSearch() {
  if (!keyword.value.trim()) return;
  loading.value = true;
  router.replace({ path: "/search", query: { q: keyword.value.trim() } });
  try {
    const r = await searchApi.search(keyword.value.trim(), 30);
    results.value = r.items;
    total.value = r.total;
  } catch { results.value = []; total.value = 0; }
  loading.value = false;
}
onMounted(() => { if (keyword.value) doSearch(); });

function go(id: number) { router.push(`/dramas/${id}`); }
</script>

<template>
  <div class="search-page">
    <div class="search-bar">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
      <input v-model="keyword" placeholder="搜索剧名、描述…" @keyup.enter="doSearch" />
      <button class="btn-search" @click="doSearch">搜索</button>
    </div>

    <div v-if="loading" class="state">🔍 搜索中…</div>
    <div v-else-if="!keyword.trim()" class="state">输入关键词开始搜索</div>
    <div v-else-if="results.length === 0" class="state">😢 没找到「{{ keyword }}」相关的剧集</div>
    <template v-else>
      <div class="result-meta">找到 <b>{{ total }}</b> 部相关剧集</div>
      <div class="grid">
        <div v-for="item in results" :key="item.id" class="card" @click="go(item.id)">
          <div class="cover">
            <img v-if="item.cover_url" :src="item.cover_url" :alt="item.title" />
            <img v-else :src="coverFor(item.title, item.category)" :alt="item.title" />
            <div class="cat-tag">{{ item.category || "剧集" }}</div>
          </div>
          <div class="info">
            <div class="title">{{ item.title }}</div>
            <div class="meta">
              <span>{{ item.episodes_count }} 集</span>
              <span class="hot">🔥 {{ item.hot_score.toLocaleString() }}</span>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.search-page { max-width: 1680px; margin: 0 auto; padding: 100px 28px 60px; }
.search-bar {
  display: flex; align-items: center; gap: 12px;
  max-width: 640px; margin: 0 auto 24px;
  padding: 10px 14px 10px 18px;
  background: var(--bg-card); border: 1px solid var(--border-strong);
  border-radius: 14px; box-shadow: 0 8px 32px rgba(0,0,0,0.3);
}
.search-bar input {
  flex: 1; background: transparent; border: none; outline: none;
  color: var(--text); font-size: 15px;
}
.search-bar input::placeholder { color: var(--text-muted); }
.btn-search {
  padding: 8px 22px; border-radius: 10px; border: none; cursor: pointer;
  background: var(--primary-grad); color: #fff; font-weight: 600; font-size: 14px;
}
.state { padding: 80px; text-align: center; color: var(--text-muted); font-size: 15px; }
.result-meta { margin-bottom: 20px; color: var(--text-dim); font-size: 14px; }
.result-meta b { color: var(--primary); }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(168px, 1fr)); gap: 20px; }
.card { background: var(--bg-card); border-radius: 14px; overflow: hidden; cursor: pointer; transition: transform 0.2s; border: 1px solid var(--border); }
.card:hover { transform: translateY(-2px); border-color: rgba(251,114,153,0.3); box-shadow: 0 12px 48px rgba(251,114,153,0.2); }
.cover { position: relative; aspect-ratio: 3/4; background: #1a1b23; }
.cover img { width: 100%; height: 100%; object-fit: cover; }
.cat-tag { position: absolute; top: 8px; left: 8px; padding: 3px 10px; border-radius: 4px; background: rgba(0,0,0,0.55); color: var(--primary-2); font-size: 12px; }
.info { padding: 12px 14px 14px; }
.title { font-size: 16px; font-weight: 700; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.meta { display: flex; justify-content: space-between; margin-top: 6px; font-size: 12px; color: var(--text-muted); }
.hot { color: var(--primary-2); font-weight: 600; }
</style>
