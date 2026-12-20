<script setup lang="ts">
import { ref, onMounted } from "vue";
import { adminApi, type AdminStats } from "@/api/admin";

const stats = ref<AdminStats | null>(null);

onMounted(async () => {
  try {
    stats.value = await adminApi.stats();
    console.log("[Dashboard] stats loaded:", stats.value);
  } catch (e) {
    console.error("[Dashboard] stats failed:", e);
  }
});

function pct(approved: number, rejected: number) {
  const total = approved + rejected;
  if (total === 0) return 0;
  return Math.round((approved / total) * 100);
}
</script>

<template>
  <div>
    <h1 class="page-title">📊 仪表盘</h1>

    <div v-if="!stats" class="loading">加载中...</div>
    <template v-else>
      <!-- 主统计卡 -->
      <div class="cards-grid">
        <div class="stat-card">
          <div class="label">总用户</div>
          <div class="num">{{ stats.users_total }}</div>
          <div class="sub">封禁 {{ stats.users_banned }}</div>
        </div>
        <div class="stat-card">
          <div class="label">剧集</div>
          <div class="num">{{ stats.dramas_total }}</div>
          <div class="sub">上架 {{ stats.dramas_published }}</div>
        </div>
        <div class="stat-card">
          <div class="label">集数</div>
          <div class="num">{{ stats.episodes_total }}</div>
        </div>
        <div class="stat-card">
          <div class="label">评论</div>
          <div class="num">{{ stats.comments_total }}</div>
        </div>
      </div>

      <!-- 审核统计 -->
      <h2 class="section-title">💬 评论审核</h2>
      <div class="review-grid">
        <div class="review-card warn">
          <div class="r-label">⏳ 待审</div>
          <div class="r-num">{{ stats.comment_pending }}</div>
          <div class="r-sub" v-if="stats.comment_pending === 0">全部处理完毕 ✨</div>
          <a v-else class="r-sub clickable" @click="$router.push('/admin/comments?status=pending')">去处理 →</a>
        </div>
        <div class="review-card ok">
          <div class="r-label">✅ 通过率</div>
          <div class="r-num">{{ pct(stats.comment_approved, stats.comment_rejected) }}%</div>
          <div class="progress">
            <div class="bar ok" :style="{ width: pct(stats.comment_approved, stats.comment_rejected) + '%' }"></div>
          </div>
          <div class="r-sub">{{ stats.comment_approved }} / {{ stats.comment_approved + stats.comment_rejected }}</div>
        </div>
        <div class="review-card bad">
          <div class="r-label">❌ 驳回率</div>
          <div class="r-num">{{ 100 - pct(stats.comment_approved, stats.comment_rejected) }}%</div>
          <div class="progress">
            <div class="bar bad" :style="{ width: (100 - pct(stats.comment_approved, stats.comment_rejected)) + '%' }"></div>
          </div>
          <div class="r-sub">{{ stats.comment_rejected }} / {{ stats.comment_approved + stats.comment_rejected }}</div>
        </div>
      </div>

      <!-- 风控 -->
      <h2 class="section-title">🚫 风控</h2>
      <div class="cards-grid">
        <div class="stat-card">
          <div class="label">24h 违禁命中</div>
          <div class="num danger">{{ stats.warn_records_24h }}</div>
          <div class="sub">触发自动封禁阈值：累计 3 次</div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.page-title { font-size: 24px; font-weight: 800; color: #fff; margin: 0 0 20px; }
.section-title { font-size: 16px; font-weight: 700; color: #fff; margin: 28px 0 14px; }
.loading { padding: 80px; text-align: center; color: #555; }

.cards-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card {
  background: #15161c; border: 1px solid rgba(255,255,255,0.05);
  border-radius: 14px; padding: 20px;
}
.stat-card .label { font-size: 12px; color: #6b6f7a; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 1px; }
.stat-card .num { font-size: 30px; font-weight: 800; color: #fff; }
.stat-card .num.danger { color: #ef4444; }
.stat-card .sub { font-size: 12px; color: #555; margin-top: 6px; }

.review-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.review-card { background: #15161c; border-radius: 14px; padding: 20px; border: 1px solid rgba(255,255,255,0.05); }
.review-card .r-label { font-size: 12px; color: #6b6f7a; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 1px; }
.review-card .r-num { font-size: 28px; font-weight: 800; margin-bottom: 10px; }
.review-card.warn .r-num { color: #A78BFA; }
.review-card.ok .r-num { color: #22c55e; }
.review-card.bad .r-num { color: #ef4444; }
.review-card .r-sub { font-size: 12px; color: #555; margin-top: 8px; }
.review-card .r-sub.clickable { color: #A78BFA; cursor: pointer; }
.progress { height: 6px; background: #1a1b23; border-radius: 3px; overflow: hidden; }
.bar { height: 100%; border-radius: 3px; transition: width 0.4s; }
.bar.ok { background: #22c55e; }
.bar.bad { background: #ef4444; }
</style>
