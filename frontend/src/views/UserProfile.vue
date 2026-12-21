<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import http from "@/api/http";
import { coverFor } from "@/utils/image";

const route = useRoute();
const router = useRouter();
const userId = computed(() => Number(route.params.id));

const user = ref<any>(null);
const loading = ref(true);

const commentedDramas = ref<any[]>([]);
const recentComments = ref<any[]>([]);
const favorites = ref<any[]>([]);
const watching = ref<any[]>([]);

onMounted(async () => {
  try {
    const u: any = await http.get(`/auth/users/${userId.value}`);
    user.value = u;

    // 4 个请求并发
    const [dramas, comments, favs, watchs]: any[] = await Promise.all([
      http.get(`/comments/by-user/${userId.value}`),
      http.get(`/comments/by-user/${userId.value}/recent?limit=6`),
      http.get(`/favorites/by-user/${userId.value}`),
      http.get(`/profile/watching/by-user/${userId.value}`),
    ]);

    commentedDramas.value = (dramas || []).map((d: any) => ({
      ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
    }));
    recentComments.value = comments || [];
    favorites.value = (favs || []).map((d: any) => ({
      ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
    }));
    watching.value = (watchs || []).map((d: any) => ({
      ...d, _aiCover: d.cover_url || coverFor(d.title, d.category),
    }));
  } catch (e) {
    console.error("[UserProfile] failed:", e);
  }
  loading.value = false;
});

const initial = computed(() => user.value?.nickname?.charAt(0)?.toUpperCase() || "?");
const joinDate = computed(() => {
  if (!user.value?.created_at) return "";
  return new Date(user.value.created_at).toLocaleDateString("zh-CN");
});
const activeDays = computed(() => {
  if (!user.value?.created_at) return 0;
  const ms = Date.now() - new Date(user.value.created_at).getTime();
  return Math.max(1, Math.floor(ms / 86_400_000));
});

// 根据用户数据自动生成签名
const tagline = computed(() => {
  if (!user.value) return "";
  const n = user.value.nickname;
  const c = user.value.comments_count || 0;
  const f = user.value.favorites_count || 0;
  const w = user.value.watching_count || 0;
  if (user.value.role === "admin") return "🎬 巨浪管理员 · 守护追剧社区";
  if (c >= 30) return `"${n}" 剧评人，已发布 ${c} 条热评`;
  if (w >= 5) return `"${n}" 追剧进行中，正追 ${w} 部好剧`;
  if (f >= 5) return `"${n}" 的收藏夹已收藏 ${f} 部心头好`;
  return `"${n}" 刚加入巨浪，欢迎来逛~`;
});

function goDrama(id: number) { router.push(`/dramas/${id}`); }
function goHome() { router.push("/"); }

function pct(n: number, total: number) {
  if (!total) return 0;
  return Math.round((n / total) * 100);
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
  if (d < 30) return `${d} 天前`;
  return new Date(iso).toLocaleDateString("zh-CN");
}
</script>

<template>
  <div class="profile-page" v-if="!loading">
    <!-- ============ Hero ============ -->
    <div class="p-hero">
      <div class="p-hero-bg"></div>
      <div class="p-hero-inner">
        <div class="p-avatar">{{ initial }}</div>
        <div class="p-info">
          <h1 class="p-name">{{ user?.nickname }}</h1>
          <div class="p-tagline">{{ tagline }}</div>
          <div class="p-meta">
            <span class="p-badge" :class="user?.role">
              {{ user?.role === "admin" ? "🛡️ 管理员" : "🎭 剧友" }}
            </span>
            <span class="p-dot">·</span>
            <span class="p-join">📅 加入于 {{ joinDate }}</span>
            <span class="p-dot">·</span>
            <span class="p-join">🔥 活跃 {{ activeDays }} 天</span>
          </div>
        </div>
      </div>
    </div>

    <!-- ============ 统计卡 ============ -->
    <div class="p-stats">
      <div class="p-stat">
        <div class="p-stat-num">{{ user?.comments_count || 0 }}</div>
        <div class="p-stat-label">💬 评论</div>
      </div>
      <div class="p-stat">
        <div class="p-stat-num">{{ user?.favorites_count || 0 }}</div>
        <div class="p-stat-label">⭐ 收藏</div>
      </div>
      <div class="p-stat">
        <div class="p-stat-num">{{ user?.watching_count || 0 }}</div>
        <div class="p-stat-label">📺 追剧中</div>
      </div>
    </div>

    <!-- ============ 主内容区：左评论流 + 右剧集 ============ -->
    <div class="p-main">
      <!-- 左栏：最近动态 -->
      <div class="p-col p-col-left">
        <section v-if="recentComments.length > 0" class="p-section">
          <h2 class="p-section-title">
            <span class="p-title-icon">💬</span>
            最近动态
          </h2>
          <div class="p-feed">
            <div v-for="c in recentComments" :key="c.id" class="p-feed-item">
              <div class="p-feed-cover" @click="goDrama(c.drama_id)">
                <img
                  v-if="c.drama_cover"
                  :src="c.drama_cover"
                  :alt="c.drama_title"
                  loading="lazy"
                />
                <div v-else class="p-feed-cover-fallback">🎬</div>
              </div>
              <div class="p-feed-body">
                <div class="p-feed-head">
                  <span class="p-feed-drama" @click="goDrama(c.drama_id)">
                    {{ c.drama_title }}
                  </span>
                  <span class="p-feed-time">{{ timeAgo(c.created_at) }}</span>
                </div>
                <div class="p-feed-content">{{ c.content }}</div>
                <div class="p-feed-foot">
                  <span>❤️ {{ c.likes_count }}</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section v-if="recentComments.length === 0" class="p-empty">
          <div class="p-empty-icon">💭</div>
          <div class="p-empty-text">这位剧友还没发表过评论</div>
        </section>
      </div>

      <!-- 右栏：追剧 + 收藏 -->
      <div class="p-col p-col-right">
        <!-- 追剧中 -->
        <section v-if="watching.length > 0" class="p-section p-section-tight">
          <h2 class="p-section-title">
            <span class="p-title-icon">📺</span>
            正在追
          </h2>
          <div class="p-mini-list">
            <div
              v-for="d in watching"
              :key="d.id"
              class="p-mini-item"
              @click="goDrama(d.id)"
            >
              <div class="p-mini-cover">
                <img :src="d._aiCover" :alt="d.title" loading="lazy" />
              </div>
              <div class="p-mini-info">
                <div class="p-mini-title">{{ d.title }}</div>
                <div class="p-mini-meta">
                  看到 {{ d.episode_number }} / {{ d.episodes_count }} 集
                </div>
              </div>
              <div class="p-mini-progress">
                <div
                  class="p-mini-bar"
                  :style="{ width: pct(d.episode_number, d.episodes_count) + '%' }"
                ></div>
              </div>
            </div>
          </div>
        </section>

        <!-- 收藏 -->
        <section v-if="favorites.length > 0" class="p-section p-section-tight">
          <h2 class="p-section-title">
            <span class="p-title-icon">⭐</span>
            收藏的剧
          </h2>
          <div class="p-mini-grid">
            <div
              v-for="d in favorites"
              :key="d.id"
              class="p-mini-card"
              @click="goDrama(d.id)"
            >
              <div class="p-mini-card-cover">
                <img :src="d._aiCover" :alt="d.title" loading="lazy" />
              </div>
              <div class="p-mini-card-title">{{ d.title }}</div>
              <div class="p-mini-card-meta">{{ d.category }}</div>
            </div>
          </div>
        </section>
      </div>
    </div>

    <!-- ============ 评论过的剧集（大图墙） ============ -->
    <section v-if="commentedDramas.length > 0" class="p-section">
      <h2 class="p-section-title">
        <span class="p-title-icon">🎬</span>
        评论过的剧集
        <span class="p-section-count">{{ commentedDramas.length }}</span>
      </h2>
      <div class="p-cards">
        <div
          v-for="d in commentedDramas"
          :key="d.id"
          class="p-card"
          @click="goDrama(d.id)"
        >
          <div class="p-card-cover">
            <img :src="d._aiCover" :alt="d.title" loading="lazy" />
          </div>
          <div class="p-card-info">
            <div class="p-card-title">{{ d.title }}</div>
            <div class="p-card-meta">{{ d.category }} · {{ d.episodes_count }} 集</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 全空状态 -->
    <div
      v-if="
        commentedDramas.length === 0 &&
        recentComments.length === 0 &&
        favorites.length === 0 &&
        watching.length === 0
      "
      class="p-empty"
    >
      <div class="p-empty-icon">🎬</div>
      <div class="p-empty-text">这位剧友还没有任何追剧记录</div>
      <button class="p-empty-btn" @click="goHome">去首页看看</button>
    </div>
  </div>
</template>

<style scoped>
.profile-page {
  min-height: 100vh;
  padding-bottom: 60px;
}

/* ============ Hero ============ */
.p-hero {
  position: relative;
  padding: 64px 0 36px;
  overflow: hidden;
}
.p-hero-bg {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, #fb7299 0%, #a78bfa 50%, #6b9bff 100%);
  opacity: 0.2;
  filter: blur(48px);
}
.p-hero-inner {
  position: relative;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 28px;
  display: flex;
  gap: 28px;
  align-items: center;
}
.p-avatar {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  background: linear-gradient(135deg, #fb7299, #a78bfa);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  font-weight: 800;
  color: #fff;
  box-shadow: 0 8px 32px rgba(251, 114, 153, 0.4);
  flex-shrink: 0;
}
.p-info {
  flex: 1;
  min-width: 0;
}
.p-name {
  font-size: 32px;
  font-weight: 800;
  color: #fff;
  margin: 0 0 8px 0;
  letter-spacing: 0.5px;
}
.p-tagline {
  font-size: 15px;
  color: #c4c9da;
  margin-bottom: 12px;
  line-height: 1.5;
}
.p-meta {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}
.p-badge {
  padding: 3px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}
.p-badge.admin {
  background: rgba(251, 114, 153, 0.2);
  color: #fb7299;
  border: 1px solid rgba(251, 114, 153, 0.4);
}
.p-badge.user {
  background: rgba(167, 139, 250, 0.2);
  color: #a78bfa;
  border: 1px solid rgba(167, 139, 250, 0.4);
}
.p-dot {
  color: #4a5168;
  font-size: 12px;
}
.p-join {
  color: #8b8fa3;
  font-size: 14px;
}

/* ============ Stats ============ */
.p-stats {
  max-width: 1200px;
  margin: 20px auto;
  padding: 0 28px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}
.p-stat {
  background: linear-gradient(135deg, #14171f 0%, #1a1e2b 100%);
  border: 1px solid #222735;
  border-radius: 14px;
  padding: 20px;
  text-align: center;
  transition: transform 0.2s, border-color 0.2s;
}
.p-stat:hover {
  transform: translateY(-2px);
  border-color: rgba(251, 114, 153, 0.3);
}
.p-stat-num {
  font-size: 36px;
  font-weight: 800;
  background: linear-gradient(135deg, #fb7299, #a78bfa);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.p-stat-label {
  font-size: 13px;
  color: #8b8fa3;
  margin-top: 2px;
}

/* ============ Main 2-col ============ */
.p-main {
  max-width: 1200px;
  margin: 0 auto;
  padding: 8px 28px;
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 24px;
}

/* ============ Section ============ */
.p-section {
  margin-bottom: 28px;
}
.p-section-tight {
  margin-bottom: 24px;
}
.p-section-title {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
  margin: 0 0 14px 0;
  display: flex;
  align-items: center;
  gap: 8px;
}
.p-title-icon {
  font-size: 20px;
}
.p-section-count {
  font-size: 13px;
  color: #8b8fa3;
  font-weight: 500;
  background: #1a1e2b;
  padding: 2px 10px;
  border-radius: 12px;
  margin-left: 4px;
}

/* ============ Feed (最近动态) ============ */
.p-feed {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.p-feed-item {
  display: flex;
  gap: 12px;
  background: #14171f;
  border: 1px solid #222735;
  border-radius: 12px;
  padding: 12px;
  transition: border-color 0.2s;
}
.p-feed-item:hover {
  border-color: rgba(251, 114, 153, 0.3);
}
.p-feed-cover {
  width: 72px;
  height: 96px;
  border-radius: 8px;
  overflow: hidden;
  flex-shrink: 0;
  cursor: pointer;
  background: #1a1e2b;
}
.p-feed-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.p-feed-cover-fallback {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}
.p-feed-body {
  flex: 1;
  min-width: 0;
}
.p-feed-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}
.p-feed-drama {
  font-size: 13px;
  font-weight: 600;
  color: #a78bfa;
  cursor: pointer;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 70%;
}
.p-feed-drama:hover {
  color: #fb7299;
}
.p-feed-time {
  font-size: 12px;
  color: #5f6478;
  flex-shrink: 0;
}
.p-feed-content {
  font-size: 14px;
  color: #d4d7e3;
  line-height: 1.55;
  margin-bottom: 6px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.p-feed-foot {
  font-size: 12px;
  color: #8b8fa3;
}

/* ============ 追剧中 list ============ */
.p-mini-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.p-mini-item {
  display: flex;
  gap: 10px;
  align-items: center;
  background: #14171f;
  border: 1px solid #222735;
  border-radius: 10px;
  padding: 10px;
  cursor: pointer;
  transition: border-color 0.2s;
}
.p-mini-item:hover {
  border-color: rgba(251, 114, 153, 0.3);
}
.p-mini-cover {
  width: 48px;
  height: 64px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
  background: #1a1e2b;
}
.p-mini-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.p-mini-info {
  flex: 1;
  min-width: 0;
}
.p-mini-title {
  font-size: 13px;
  font-weight: 600;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.p-mini-meta {
  font-size: 11px;
  color: #8b8fa3;
  margin-top: 2px;
}
.p-mini-progress {
  width: 50px;
  height: 4px;
  background: #222735;
  border-radius: 2px;
  overflow: hidden;
  flex-shrink: 0;
}
.p-mini-bar {
  height: 100%;
  background: linear-gradient(90deg, #fb7299, #a78bfa);
  border-radius: 2px;
  transition: width 0.3s;
}

/* ============ 收藏 mini grid ============ */
.p-mini-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}
.p-mini-card {
  cursor: pointer;
  border-radius: 8px;
  overflow: hidden;
  transition: transform 0.2s;
}
.p-mini-card:hover {
  transform: translateY(-3px);
}
.p-mini-card-cover {
  aspect-ratio: 3/4;
  border-radius: 8px;
  overflow: hidden;
  background: #1a1e2b;
}
.p-mini-card-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.p-mini-card-title {
  font-size: 12px;
  font-weight: 600;
  color: #fff;
  margin-top: 5px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.p-mini-card-meta {
  font-size: 11px;
  color: #8b8fa3;
}

/* ============ Cards wall ============ */
.p-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 14px;
}
.p-card {
  cursor: pointer;
  border-radius: 12px;
  overflow: hidden;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  border: 1px solid transparent;
}
.p-card:hover {
  transform: translateY(-4px);
  border-color: rgba(251, 114, 153, 0.4);
  box-shadow: 0 8px 24px rgba(251, 114, 153, 0.25);
}
.p-card-cover {
  aspect-ratio: 3/4;
  overflow: hidden;
  border-radius: 10px;
}
.p-card-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.p-card-info {
  padding: 0 2px;
}
.p-card-title {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
  margin-top: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.p-card-meta {
  font-size: 12px;
  color: #8b8fa3;
  margin-top: 2px;
}

/* ============ Empty ============ */
.p-empty {
  max-width: 1200px;
  margin: 60px auto;
  text-align: center;
  padding: 40px;
}
.p-empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}
.p-empty-text {
  color: #8b8fa3;
  margin-bottom: 20px;
}
.p-empty-btn {
  padding: 10px 24px;
  border-radius: 24px;
  border: none;
  background: linear-gradient(135deg, #fb7299, #a78bfa);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}

/* ============ Responsive ============ */
@media (max-width: 900px) {
  .p-main {
    grid-template-columns: 1fr;
  }
  .p-mini-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}
@media (max-width: 600px) {
  .p-stats {
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }
  .p-stat {
    padding: 14px 8px;
  }
  .p-stat-num {
    font-size: 26px;
  }
  .p-avatar {
    width: 72px;
    height: 72px;
    font-size: 30px;
  }
  .p-name {
    font-size: 24px;
  }
  .p-mini-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>
