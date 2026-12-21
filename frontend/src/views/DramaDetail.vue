<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter, RouterLink } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { dramasApi, type DramaDetail } from "@/api/dramas";
import { commentsApi, type CommentOut } from "@/api/comments";
import { favoritesApi } from "@/api/misc";
import { useAuthStore } from "@/stores/auth";
import { coverFor } from "@/utils/image";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const id = computed(() => Number(route.params.id));
const drama = ref<any>(null);
const comments = ref<CommentOut[]>([]);
const commentInput = ref("");
const commentLoading = ref(false);
const faved = ref(false);
const similarList = ref<any[]>([]);

async function load() {
  try {
    const d: any = await dramasApi.detail(id.value);
    drama.value = { ...d, _aiCover: d.cover_url || coverFor(d.title, d.category) };
  } catch {}
  try { comments.value = await commentsApi.list(id.value, 100); } catch {}
  try {
    const favs = await favoritesApi.list();
    faved.value = favs.some((f: any) => f.drama_id === id.value);
  } catch {}
  try { similarList.value = await dramasApi.similar(id.value, 6); } catch {}
}
onMounted(load);

function goPlay(epId: number) { router.push(`/dramas/${id.value}/ep/${epId}`); }

async function toggleFav() {
  if (!auth.isLoggedIn) { router.push({ path: "/login", query: { redirect: `/dramas/${id.value}` } }); return; }
  try {
    if (faved.value) { await favoritesApi.remove(id.value); ElMessage.success("已取消收藏"); }
    else { await favoritesApi.add(id.value); ElMessage.success("⭐ 已加入收藏"); }
  } catch {}
  faved.value = !faved.value;
}

async function submitComment() {
  if (!auth.isLoggedIn) { router.push({ path: "/login", query: { redirect: `/dramas/${id.value}` } }); return; }
  const text = commentInput.value.trim();
  if (!text) return ElMessage.warning("说点什么吧~");
  commentLoading.value = true;
  try {
    const c = await commentsApi.create({ drama_id: id.value, content: text });
    commentInput.value = "";
    if (c.moderation_status === "pending") {
      ElMessage({ type: "warning", message: "⚠️ 内容疑似敏感，已提交人工审核", duration: 4000 });
    } else {
      comments.value.unshift(c);
      ElMessage.success("发布成功");
    }
  } catch {}
  commentLoading.value = false;
}

async function likeComment(c: CommentOut) {
  try { const u = await commentsApi.like(c.id); c.likes_count = u.likes_count; } catch {}
}

async function removeComment(c: CommentOut) {
  await ElMessageBox.confirm("确定删除？", "提示", { type: "warning" });
  try {
    await commentsApi.remove(c.id);
    comments.value = comments.value.filter(x => x.id !== c.id);
    ElMessage.success("已删除");
  } catch {}
}
</script>

<template>
  <div v-if="drama" class="detail">
    <!-- 顶部横幅 Hero -->
    <section class="banner">
      <div class="banner-bg">
        <img :src="drama._aiCover" :alt="drama.title" />
      </div>
      <div class="banner-overlay"></div>
      <div class="banner-vignette"></div>

      <div class="banner-content">
        <div class="poster-wrap">
          <div class="poster">
            <img :src="drama._aiCover" :alt="drama.title" />
          </div>
          <div class="poster-glow"></div>
        </div>

        <div class="info">
          <div class="info-top">
            <span class="premium-tag">⭐ Julang Originals</span>
            <span v-if="drama.category" class="cat-tag">{{ drama.category }}</span>
          </div>
          <h1 class="title">{{ drama.title }}</h1>
          <div class="meta">
            <span class="meta-item">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M7 4v16M17 4v16"/></svg>
              {{ drama.episodes_count }} 集
            </span>
            <span class="sep">•</span>
            <span class="meta-item hot">🔥 {{ (drama.hot_score || 0).toLocaleString() }} 热度</span>
            <span class="sep">•</span>
            <span class="meta-item">🏆 分类 #{{ drama.rank_in_category }}</span>
            <span class="sep">•</span>
            <span class="meta-item">🌐 全站 #{{ drama.rank_all }}</span>
          </div>

          <!-- 标签 -->
          <div v-if="drama.tags?.length" class="tags">
            <span v-for="tag in drama.tags.slice(0, 6)" :key="tag" class="tag">#{{ tag }}</span>
          </div>

          <p class="desc">{{ drama.description || "暂无简介" }}</p>

          <!-- 观看数据条 -->
          <div class="stats-row">
            <div class="stat-pill">
              <span class="sp-num">{{ drama.comments_count || 0 }}</span>
              <span class="sp-lbl">💬 评论</span>
            </div>
            <div class="stat-pill">
              <span class="sp-num">{{ drama.favorites_count || 0 }}</span>
              <span class="sp-lbl">⭐ 收藏</span>
            </div>
            <div class="stat-pill">
              <span class="sp-num">{{ drama.watching_count || 0 }}</span>
              <span class="sp-lbl">📺 追剧中</span>
            </div>
          </div>
          <div class="actions">
            <button class="btn-play-big" @click="goPlay(drama.episodes[0]?.id)">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
              立即播放
            </button>
            <button class="btn-fav" :class="{ active: faved }" @click="toggleFav">
              <svg width="16" height="16" viewBox="0 0 24 24" :fill="faved ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>
              {{ faved ? "已收藏" : "加入收藏" }}
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- 热评墙 -->
    <section v-if="drama.top_comments?.length" class="panel hot-comments">
      <div class="panel-head">
        <h2 class="panel-title">
          <span class="title-ico">🔥</span>
          剧友热评 TOP {{ drama.top_comments.length }}
        </h2>
        <div class="panel-tip">按点赞数排序</div>
      </div>
      <div class="hc-list">
        <div
          v-for="c in drama.top_comments"
          :key="c.id"
          class="hc-item"
          @click="$router.push(`/user/${c.user_id}`)"
        >
          <div class="hc-avatar">{{ c.user_nickname.charAt(0).toUpperCase() }}</div>
          <div class="hc-body">
            <div class="hc-nick">{{ c.user_nickname }}</div>
            <div class="hc-content">"{{ c.content }}"</div>
          </div>
          <div class="hc-likes">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M7 10v12M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H7V10l5-7a3 3 0 0 1 3 3Z"/></svg>
            {{ c.likes_count }}
          </div>
        </div>
      </div>
    </section>

    <!-- 选集 -->
    <section class="panel anim-in">
      <div class="panel-head">
        <h2 class="panel-title">
          <span class="title-ico">📺</span>
          选集 <span class="count">({{ drama.episodes.length }} 集)</span>
        </h2>
        <div class="panel-tip">点击集数开始播放</div>
      </div>
      <div class="ep-grid">
        <button
          v-for="ep in drama.episodes"
          :key="ep.id"
          class="ep-btn"
          @click="goPlay(ep.id)"
        >
          <span class="ep-num">{{ ep.number }}</span>
          <span class="ep-label">第 {{ ep.number }} 集</span>
        </button>
      </div>
    </section>

    <!-- 评论 -->
    <section class="panel anim-in" style="animation-delay: 0.1s">
      <div class="panel-head">
        <h2 class="panel-title">
          <span class="title-ico">💬</span>
          全部评论 <span class="count">({{ comments.length }})</span>
        </h2>
      </div>

      <div class="comment-input">
        <div class="ci-avatar">{{ (auth.user?.nickname || "游").charAt(0).toUpperCase() }}</div>
        <textarea
          v-model="commentInput"
          rows="2"
          maxlength="500"
          placeholder="说点什么吧～ 登录后可发布"
          :disabled="commentLoading"
          @keydown.enter.exact.prevent="submitComment"
        ></textarea>
        <button class="btn-send" :disabled="commentLoading || !commentInput.trim()" @click="submitComment">
          {{ commentLoading ? "发送中…" : "发布" }}
        </button>
      </div>

      <div v-if="comments.length === 0" class="empty-comments">
        <div class="empty-ico">💭</div>
        <div>还没有评论，快来抢沙发</div>
      </div>

      <div v-for="c in comments" :key="c.id" class="comment-item">
        <div class="c-avatar">{{ c.user_nickname.charAt(0).toUpperCase() }}</div>
        <div class="c-body">
          <div class="c-head">
            <router-link :to="`/user/${c.user_id}`" class="c-nick">{{ c.user_nickname }}</router-link>
            <span class="c-dot">•</span>
            <span class="c-time">{{ new Date(c.created_at).toLocaleString() }}</span>
          </div>
          <div class="c-content">{{ c.content }}</div>
          <div class="c-actions">
            <button class="c-like" :class="{ active: c.likes_count > 0 }" @click="likeComment(c)">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M7 10v12M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H7V10l5-7a3 3 0 0 1 3 3Z"/></svg>
              {{ c.likes_count }}
            </button>
            <button v-if="auth.isLoggedIn && auth.user?.id === c.user_id" class="c-del" @click="removeComment(c)">删除</button>
          </div>
        </div>
      </div>
    </section>

    <!-- 相似推荐 -->
    <section v-if="similarList.length > 0" class="similar">
      <h2 class="panel-title">🎬 相似推荐</h2>
      <div class="similar-grid">
        <div v-for="s in similarList" :key="s.id" class="s-card" @click="$router.push(`/dramas/${s.id}`)">
          <div class="s-cover">
            <img v-if="s.cover_url" :src="s.cover_url" :alt="s.title" />
            <img v-else :src="coverFor(s.title, s.category)" :alt="s.title" />
          </div>
          <div class="s-info">
            <div class="s-title">{{ s.title }}</div>
            <div class="s-meta">
              <span class="s-cat">{{ s.category }}</span>
              <span class="s-ep">{{ s.episodes_count }} 集</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
  <div v-else class="loading">加载中…</div>
</template>

<style scoped>
.detail { padding-bottom: 40px; }

/* ===== Banner ===== */
.banner {
  position: relative; overflow: hidden;
  min-height: 480px;
  margin-bottom: 24px;
}
.banner-bg {
  position: absolute; inset: 0;
  overflow: hidden;
}
.banner-bg img {
  width: 100%; height: 100%; object-fit: cover; object-position: center;
  filter: blur(50px) brightness(0.22) saturate(1.2);
}
.banner-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(90deg, rgba(7,8,13,0.95) 0%, rgba(7,8,13,0.7) 40%, rgba(7,8,13,0.4) 70%, transparent 100%);
}
.banner-vignette {
  position: absolute; inset: 0;
  background: radial-gradient(ellipse at center, transparent 50%, rgba(7,8,13,0.8) 100%);
}

.banner-content {
  position: relative; z-index: 2;
  max-width: 1400px; margin: 0 auto; padding: 80px 36px 40px;
  display: flex; gap: 40px; align-items: flex-end;
  min-height: 480px;
}

/* Poster */
.poster-wrap { position: relative; flex-shrink: 0; }
.poster {
  width: 220px; aspect-ratio: 3/4; border-radius: 18px; overflow: hidden;
  box-shadow:
    0 24px 64px rgba(0,0,0,0.6),
    0 0 0 1px rgba(255,255,255,0.08);
}
.poster img { width: 100%; height: 100%; object-fit: cover; }
.poster-glow {
  position: absolute; inset: -16px; border-radius: 24px;
  background: radial-gradient(circle, rgba(251,114,153,0.3), transparent 70%);
  filter: blur(40px); z-index: -1;
  animation: pulse-glow 4s ease-in-out infinite;
}

/* Info */
.info { flex: 1; min-width: 0; max-width: 600px; }
.info-top { display: flex; gap: 10px; margin-bottom: 14px; }
.premium-tag {
  font-size: 11px; font-weight: 700; color: #A78BFA;
  padding: 4px 10px; border-radius: 6px;
  background: rgba(251,114,153,0.1);
  border: 1px solid rgba(251,114,153,0.2);
  letter-spacing: 0.5px;
}
.cat-tag {
  font-size: 11px; font-weight: 600; color: #00d4ff;
  padding: 4px 10px; border-radius: 6px;
  background: rgba(0,212,255,0.1);
  border: 1px solid rgba(0,212,255,0.2);
}

.title {
  font-size: clamp(32px, 4.5vw, 48px); font-weight: 900;
  color: #fff; letter-spacing: -1px; line-height: 1.15;
  margin: 0 0 16px;
}
.meta { display: flex; gap: 12px; align-items: center; margin-bottom: 16px; }
.meta-item {
  display: inline-flex; align-items: center; gap: 6px;
  font-size: 13px; color: var(--text-dim);
}
.meta-item.hot { color: #A78BFA; font-weight: 600; }
.sep { color: var(--border-strong); }

.desc {
  font-size: 14px; color: var(--text-dim); line-height: 1.8;
  margin: 0 0 24px;
  display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical;
  overflow: hidden;
}

.actions { display: flex; gap: 14px; }
.btn-play-big {
  display: inline-flex; align-items: center; gap: 10px;
  padding: 14px 32px; border-radius: 12px; border: none; cursor: pointer;
  background: #fff; color: #0a0b12;
  font-size: 15px; font-weight: 700;
  transition: all 0.25s;
  box-shadow: 0 8px 32px rgba(255,255,255,0.15);
}
.btn-play-big:hover { transform: translateY(-2px); box-shadow: 0 12px 40px rgba(255,255,255,0.25); }

.btn-fav {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 14px 24px; border-radius: 12px; cursor: pointer;
  background: rgba(255,255,255,0.08); color: #fff;
  border: 1px solid rgba(255,255,255,0.15);
  font-size: 14px; font-weight: 600;
  backdrop-filter: blur(8px);
  transition: all 0.2s;
}
.btn-fav:hover { border-color: rgba(251,114,153,0.5); color: #A78BFA; }
.btn-fav.active {
  background: linear-gradient(135deg, rgba(251,114,153,0.2), rgba(167,139,250,0.2));
  border-color: rgba(251,114,153,0.4); color: #A78BFA;
}

/* ===== 通用面板 ===== */
.panel {
  max-width: 1400px; margin: 0 auto; padding: 0 36px;
  margin-bottom: 40px;
}
.panel-head {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 18px;
}
.panel-title {
  display: flex; align-items: center; gap: 10px;
  font-size: 24px; font-weight: 800; color: #fff;
  letter-spacing: -0.5px;
}
.title-ico { font-size: 18px; }
.panel-title .count { font-size: 13px; font-weight: 400; color: var(--text-muted); }
.panel-tip { font-size: 12px; color: var(--text-muted); }

/* ===== 选集 ===== */
.ep-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 12px;
}
.ep-btn {
  display: flex; flex-direction: column; gap: 4px;
  padding: 14px 16px; border-radius: 12px; cursor: pointer;
  background: var(--bg-card); border: 1px solid var(--border);
  color: var(--text-dim); text-align: left;
  transition: all 0.2s;
}
.ep-btn:hover {
  border-color: rgba(251,114,153,0.4); color: #fff;
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.3);
}
.ep-num { font-size: 20px; font-weight: 800; color: #fff; }
.ep-label { font-size: 12px; color: var(--text-muted); }

/* ===== 评论 ===== */
.comment-input {
  display: flex; gap: 12px; align-items: flex-start;
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 14px; padding: 16px; margin-bottom: 24px;
  transition: all 0.2s;
}
.comment-input:focus-within { border-color: rgba(251,114,153,0.3); background: var(--bg-hover); }
.ci-avatar {
  width: 36px; height: 36px; display: grid; place-items: center; flex-shrink: 0;
  background: var(--primary-grad); border-radius: 50%;
  color: #fff; font-weight: 700; font-size: 14px;
}
.comment-input textarea {
  flex: 1; background: transparent; border: none; outline: none; resize: none;
  color: var(--text); font-size: 14px; font-family: inherit;
  line-height: 1.6;
}
.comment-input textarea::placeholder { color: var(--text-muted); }
.btn-send {
  align-self: flex-end; padding: 10px 22px; border-radius: 10px; border: none; cursor: pointer;
  background: var(--primary-grad); color: #fff;
  font-size: 13px; font-weight: 600;
  transition: all 0.2s;
}
.btn-send:hover:not(:disabled) { transform: translateY(-1px); box-shadow: 0 6px 20px var(--primary-glow); }
.btn-send:disabled { opacity: 0.4; cursor: not-allowed; transform: none; box-shadow: none; }

.empty-comments {
  text-align: center; padding: 60px;
  color: var(--text-muted); font-size: 14px;
  background: var(--bg-card); border-radius: 14px; border: 1px solid var(--border);
}
.empty-ico { font-size: 36px; margin-bottom: 8px; }

.comment-item {
  display: flex; gap: 14px; padding: 16px 0;
  border-bottom: 1px solid var(--border);
}
.comment-item:last-child { border-bottom: none; }
.c-avatar {
  width: 40px; height: 40px; display: grid; place-items: center; flex-shrink: 0;
  background: var(--primary-grad); border-radius: 50%;
  color: #fff; font-weight: 700; font-size: 15px;
}
.c-body { flex: 1; min-width: 0; }
.c-head { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.c-nick { font-size: 14px; font-weight: 600; color: #fff; }
.c-dot { color: var(--border-strong); }
.c-time { font-size: 12px; color: var(--text-muted); }
.c-content { font-size: 14px; color: var(--text-dim); line-height: 1.7; word-break: break-word; margin-bottom: 8px; }
.c-actions { display: flex; gap: 16px; }
.c-like {
  display: inline-flex; align-items: center; gap: 4px;
  background: none; border: none; color: var(--text-muted);
  font-size: 12px; cursor: pointer; padding: 4px 0;
  transition: all 0.15s;
}
.c-like:hover, .c-like.active { color: #A78BFA; }
.c-del { background: none; border: none; color: #ef4444; font-size: 12px; cursor: pointer; padding: 4px 0; }

.loading { padding: 100px; text-align: center; color: var(--text-muted); }

/* 相似推荐 */
.similar { margin-top: 56px; }
.similar-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 18px; }
.s-card { background: var(--bg-card); border-radius: 12px; overflow: hidden; cursor: pointer; border: 1px solid var(--border); transition: all 0.2s; }
.s-card:hover { transform: translateY(-2px); border-color: rgba(251,114,153,0.3); box-shadow: 0 8px 28px rgba(251,114,153,0.15); }
.s-cover { aspect-ratio: 3/4; overflow: hidden; background: #1a1b23; }
.s-cover img { width: 100%; height: 100%; object-fit: cover; }
.s-info { padding: 10px 12px 12px; }
.s-title { font-size: 16px; font-weight: 700; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.s-meta { display: flex; justify-content: space-between; margin-top: 4px; font-size: 14px; color: var(--text-muted); }
.s-cat { color: var(--primary-2); }

@media (max-width: 768px) {
  .banner-content { flex-direction: column; padding: 60px 20px 40px; min-height: auto; }
  .poster { width: 160px; }
  .banner { min-height: auto; padding-bottom: 20px; }
  .panel { padding: 0 20px; }
}

/* ===== Tags ===== */
.tags { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 16px; }
.tag {
  font-size: 12px; font-weight: 500; color: #c4c9da;
  padding: 4px 12px; border-radius: 100px;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.08);
}
.tag:hover { color: #FB7299; border-color: rgba(251,114,153,0.3); cursor: default; }

/* ===== Stats Row ===== */
.stats-row { display: flex; gap: 12px; margin-bottom: 20px; }
.stat-pill {
  display: flex; flex-direction: column; gap: 2px;
  padding: 10px 16px; border-radius: 10px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
}
.sp-num {
  font-size: 18px; font-weight: 800; color: #fff;
  background: linear-gradient(135deg, #FB7299, #A78BFA);
  -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.sp-lbl { font-size: 11px; color: #8b8fa3; }

/* ===== Hot Comments Wall ===== */
.hc-list { display: flex; flex-direction: column; gap: 10px; }
.hc-item {
  display: flex; gap: 14px; align-items: center;
  padding: 14px 16px; border-radius: 12px; cursor: pointer;
  background: var(--bg-card); border: 1px solid var(--border);
  transition: all 0.2s;
}
.hc-item:hover { border-color: rgba(251,114,153,0.4); transform: translateX(4px); }
.hc-avatar {
  width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
  background: linear-gradient(135deg, #FB7299, #A78BFA);
  display: grid; place-items: center;
  color: #fff; font-weight: 700; font-size: 16px;
}
.hc-body { flex: 1; min-width: 0; }
.hc-nick { font-size: 13px; font-weight: 600; color: #FB7299; margin-bottom: 4px; }
.hc-content {
  font-size: 14px; color: var(--text-dim); line-height: 1.55;
  display: -webkit-box; -webkit-line-clamp: 1; -webkit-box-orient: vertical;
  overflow: hidden;
}
.hc-likes {
  display: flex; align-items: center; gap: 4px; flex-shrink: 0;
  font-size: 12px; font-weight: 700; color: #A78BFA;
  padding: 6px 12px; border-radius: 100px;
  background: rgba(167,139,250,0.1); border: 1px solid rgba(167,139,250,0.25);
}
</style>
