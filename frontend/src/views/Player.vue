<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter, RouterLink } from "vue-router";
import { dramasApi } from "@/api/dramas";

const route = useRoute();
const router = useRouter();
const dramaId = computed(() => Number(route.params.id));
const epId = computed(() => Number(route.params.epId));
const drama = ref<any>(null);
const epIndex = ref(0);

async function load() {
  try {
    drama.value = await dramasApi.detail(dramaId.value);
    const idx = drama.value.episodes.findIndex((e: any) => e.id === epId.value);
    if (idx >= 0) epIndex.value = idx;
  } catch {}
}
onMounted(load);

const currentEp = computed(() => drama.value?.episodes?.[epIndex.value]);
function playEp(idx: number) {
  epIndex.value = idx;
  router.replace(`/dramas/${dramaId.value}/ep/${drama.value.episodes[idx].id}`);
}
function nextEp() {
  if (epIndex.value < drama.value.episodes.length - 1) playEp(epIndex.value + 1);
}
function prevEp() {
  if (epIndex.value > 0) playEp(epIndex.value - 1);
}
function goDetail() { router.push(`/dramas/${dramaId.value}`); }
</script>

<template>
  <div v-if="drama" class="player-page">
    <!-- 顶部导航 -->
    <header class="topbar">
      <div class="topbar-inner">
        <RouterLink to="/" class="logo">
          <span class="logo-mark"><span class="logo-char">剧</span></span>
          <span class="logo-text">剧浪 Julang</span>
        </RouterLink>
        <div class="crumbs">
          <RouterLink to="/">首页</RouterLink>
          <span class="sep">/</span>
          <RouterLink to="/dramas">剧集</RouterLink>
          <span class="sep">/</span>
          <button class="crumb-link" @click="goDetail">{{ drama.title }}</button>
          <span class="sep">/</span>
          <span class="curr">第 {{ currentEp?.number }} 集</span>
        </div>
      </div>
    </header>

    <div class="player-wrap">
      <video
        :key="currentEp?.id"
        :src="currentEp?.video_url"
        controls
        autoplay
        class="player-video"
      ></video>
    </div>

    <div class="player-meta">
      <div class="meta-left">
        <button class="back-btn" @click="goDetail">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="m15 18-6-6 6-6"/></svg>
          返回详情
        </button>
        <h1 class="title">{{ drama.title }} · 第 {{ currentEp?.number }} 集</h1>
        <span v-if="currentEp?.title" class="ep-sub">{{ currentEp.title }}</span>
      </div>
      <div class="meta-nav">
        <button :disabled="epIndex === 0" class="nav-btn" @click="prevEp">← 上一集</button>
        <button :disabled="epIndex === drama.episodes.length - 1" class="nav-btn" @click="nextEp">下一集 →</button>
      </div>
    </div>

    <div class="episodes-grid">
      <button
        v-for="(ep, i) in drama.episodes"
        :key="ep.id"
        class="ep-btn"
        :class="{ active: i === epIndex }"
        @click="playEp(i)"
      >{{ ep.number }}</button>
    </div>
  </div>
  <div v-else class="loading">加载中…</div>
</template>

<style scoped>
.player-page { max-width: 1200px; margin: 0 auto; padding: 0 36px 40px; padding-top: 80px; }

/* 顶部导航 */
.topbar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 100;
  height: 64px; display: flex; align-items: center;
  background: rgba(7, 8, 13, 0.85); backdrop-filter: blur(20px) saturate(1.5);
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
.topbar-inner {
  max-width: 1400px; margin: 0 auto; padding: 0 36px; height: 100%;
  display: flex; align-items: center; gap: 20px; flex: 1;
}
.logo { display: flex; align-items: center; gap: 8px; text-decoration: none; flex-shrink: 0; }
.logo-mark { width: 32px; height: 32px; border-radius: 8px; background: linear-gradient(135deg, #FB7299, #A78BFA); display: grid; place-items: center; }
.logo-char { color: #fff; font-weight: 800; font-size: 15px; }
.logo-text { font-size: 15px; font-weight: 800; color: #fff; }
.crumbs { display: flex; align-items: center; gap: 6px; font-size: 13px; }
.crumbs a, .crumb-link { color: #989aa8; text-decoration: none; background: none; border: none; cursor: pointer; font-size: 13px; padding: 2px 6px; border-radius: 6px; transition: all 0.15s; }
.crumbs a:hover, .crumb-link:hover { color: #fff; background: rgba(255,255,255,0.05); }
.crumbs .sep { color: #3a3b44; }
.crumbs .curr { color: #A78BFA; font-weight: 600; font-size: 13px; padding: 2px 6px; }

/* 播放器 */
.player-wrap {
  position: relative; border-radius: 14px; overflow: hidden;
  background: #000; aspect-ratio: 16/9; margin-bottom: 24px;
  box-shadow: 0 12px 48px rgba(0,0,0,0.5);
  border: 1px solid rgba(255,255,255,0.06);
}
.player-video { width: 100%; height: 100%; display: block; }

.player-meta { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 24px; gap: 16px; flex-wrap: wrap; }
.meta-left { flex: 1; min-width: 0; }
.back-btn {
  display: inline-flex; align-items: center; gap: 4px;
  background: none; border: none; color: #989aa8; font-size: 12px; font-weight: 500;
  cursor: pointer; padding: 4px 10px; border-radius: 6px;
  margin-bottom: 10px; transition: all 0.15s;
}
.back-btn:hover { color: #A78BFA; background: rgba(251,114,153,0.08); }
.title { font-size: 24px; font-weight: 800; color: #fff; margin: 0 0 4px; letter-spacing: -0.5px; }
.ep-sub { font-size: 14px; color: #989aa8; }
.meta-nav { display: flex; gap: 10px; flex-shrink: 0; }
.nav-btn {
  padding: 10px 20px; border-radius: 10px; cursor: pointer;
  background: #13151e; border: 1px solid rgba(255,255,255,0.08);
  color: #c4c7cc; font-size: 13px; font-weight: 500;
  transition: all 0.15s;
}
.nav-btn:hover:not(:disabled) { border-color: rgba(251,114,153,0.4); color: #A78BFA; background: rgba(251,114,153,0.08); }
.nav-btn:disabled { opacity: 0.35; cursor: not-allowed; }

.episodes-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(52px, 1fr)); gap: 8px; }
.ep-btn {
  padding: 10px 0; border-radius: 8px; cursor: pointer;
  background: #13151e; border: 1px solid rgba(255,255,255,0.06);
  color: #c4c7cc; font-size: 13px; font-weight: 600;
  transition: all 0.15s;
}
.ep-btn:hover { border-color: rgba(251,114,153,0.4); color: #A78BFA; }
.ep-btn.active { background: linear-gradient(135deg, #FB7299, #A78BFA); border-color: transparent; color: #fff; box-shadow: 0 4px 16px rgba(251,114,153,0.3); }
.loading { padding: 100px; text-align: center; color: #6b6f7a; }

@media (max-width: 768px) {
  .player-page { padding: 0 16px 30px; padding-top: 72px; }
  .crumbs { display: none; }
  .title { font-size: 18px; }
  .meta-nav { width: 100%; justify-content: space-between; }
}
</style>
