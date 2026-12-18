<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { profileApi, type ProfileMe, type WatchingItem } from "@/api/profile";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const auth = useAuthStore();
const me = ref<ProfileMe | null>(null);
const watching = ref<WatchingItem[]>([]);
const myComments = ref<any[]>([]);
const tab = ref<"info" | "watching" | "comments">("info");
const loading = ref(true);

function coverFor(title: string, category?: string | null): string {
  const genreMap: Record<string, string> = {
    "都市": "modern city urban drama", "悬疑": "dark mysterious thriller",
    "古装": "ancient chinese costume", "科幻": "sci-fi cosmic futuristic",
    "甜宠": "romantic sweet pink", "武侠": "chinese martial arts wuxia",
  };
  const genre = genreMap[category || ""] || "cinematic drama";
  const prompt = encodeURIComponent(`${title} ${genre}, cinematic movie poster, dark moody lighting, 4K`);
  return `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${prompt}&image_size=portrait_4_3`;
}

onMounted(async () => {
  if (!auth.isLoggedIn) { router.push("/login"); return; }
  try {
    me.value = await profileApi.me();
    watching.value = await profileApi.watching();
    myComments.value = await profileApi.myComments();
  } catch {}
  loading.value = false;
});

function goDrama(id: number) { router.push(`/dramas/${id}`); }
function goPlay(w: WatchingItem) { router.push(`/dramas/${w.drama_id}/ep/${w.episode_id}`); }
async function removeWatching(dramaId: number) {
  try { await profileApi.removeWatching(dramaId); watching.value = watching.value.filter(w => w.drama_id !== dramaId); ElMessage.success("已清除"); } catch {}
}

const avatarLetter = computed(() => auth.user?.nickname?.charAt(0).toUpperCase() || "?");
</script>

<template>
  <div class="uc-page">
    <div v-if="loading" class="loading">加载中…</div>
    <template v-else-if="me">
      <!-- Header Card -->
      <div class="uc-header">
        <div class="avatar">{{ avatarLetter }}</div>
        <div class="info">
          <div class="name">{{ auth.user?.nickname }}</div>
          <div class="phone">{{ me.phone }}</div>
          <div class="tags">
            <span class="tag status" :class="me.status">{{ me.status === 'banned' ? '🚫 已封禁' : '✅ 正常' }}</span>
            <span v-if="me.warn_count > 0" class="tag warn">⚠️ L1 警告 {{ me.warn_count }}/3</span>
          </div>
        </div>
        <div class="stats">
          <div class="stat"><div class="num">{{ me.stats.comments }}</div><div class="lbl">评论</div></div>
          <div class="stat"><div class="num">{{ me.stats.watching }}</div><div class="lbl">追剧中</div></div>
        </div>
      </div>

      <!-- Tabs -->
      <div class="tabs">
        <button :class="{ active: tab === 'info' }" @click="tab = 'info'">基本信息</button>
        <button :class="{ active: tab === 'watching' }" @click="tab = 'watching'">观看历史 ({{ watching.length }})</button>
        <button :class="{ active: tab === 'comments' }" @click="tab = 'comments'">我的评论 ({{ myComments.length }})</button>
      </div>

      <!-- Tab: Info -->
      <div v-if="tab === 'info'" class="tab-content">
        <div class="info-grid">
          <div class="info-row"><span class="lbl">昵称</span><span class="val">{{ auth.user?.nickname }}</span></div>
          <div class="info-row"><span class="lbl">手机号</span><span class="val">{{ me.phone }}</span></div>
          <div class="info-row"><span class="lbl">角色</span><span class="val">{{ auth.isAdmin ? '管理员' : '普通用户' }}</span></div>
          <div class="info-row"><span class="lbl">注册时间</span><span class="val">{{ new Date(me.created_at).toLocaleDateString() }}</span></div>
          <div v-if="me.banned_until" class="info-row danger">
            <span class="lbl">🚫 封禁到期</span>
            <span class="val">{{ new Date(me.banned_until).toLocaleString() }}</span>
          </div>
          <div v-if="me.ban_reason" class="info-row danger">
            <span class="lbl">封禁原因</span>
            <span class="val">{{ me.ban_reason }}</span>
          </div>
        </div>
      </div>

      <!-- Tab: Watching -->
      <div v-else-if="tab === 'watching'" class="tab-content">
        <div v-if="watching.length === 0" class="empty">还没有观看记录，去追剧吧 🎬</div>
        <div v-else class="watching-list">
          <div v-for="w in watching" :key="w.drama_id" class="w-item">
            <div class="cover" @click="goDrama(w.drama_id)">
              <img v-if="w.drama_cover" :src="w.drama_cover" :alt="w.drama_title" />
              <img v-else :src="coverFor(w.drama_title, w.drama_category)" :alt="w.drama_title" />
            </div>
            <div class="w-info">
              <div class="title" @click="goDrama(w.drama_id)">{{ w.drama_title }}</div>
              <div class="ep-row">
                <span class="ep-badge">{{ w.episodes_count }} 集</span>
                <span class="watched">最近看到：第 {{ w.episode_number }} 集 {{ w.episode_title }}</span>
              </div>
              <div class="progress">
                <div class="play-btn" @click="goPlay(w)">▶ 继续观看</div>
                <button class="rm-btn" @click="removeWatching(w.drama_id)">清除</button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Tab: Comments -->
      <div v-else class="tab-content">
        <div v-if="myComments.length === 0" class="empty">还没发过评论，去和剧友互动吧 💬</div>
        <div v-else class="cmt-list">
          <div v-for="c in myComments" :key="c.id" class="cmt-item">
            <div class="cmt-head">
              <span class="drama" @click="goDrama(c.drama_id)">{{ c.drama_title || '未知剧集' }}</span>
              <span class="time">{{ new Date(c.created_at).toLocaleString() }}</span>
            </div>
            <div class="cmt-body">{{ c.content }}</div>
            <div class="cmt-foot">
              <span class="likes">❤️ {{ c.likes_count }}</span>
              <span class="status" :class="c.moderation_status">
                {{ c.moderation_status === 'pending' ? '⏳ 审核中' : c.moderation_status === 'rejected' ? '❌ 被拒' : '✅ 已通过' }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.uc-page { max-width: 1680px; margin: 0 auto; padding: 100px 28px 60px; }
.loading { padding: 100px; text-align: center; color: var(--text-muted); }
.empty { padding: 80px; text-align: center; color: var(--text-muted); }

/* Header */
.uc-header {
  display: flex; align-items: center; gap: 24px;
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 18px; padding: 28px 32px; margin-bottom: 24px;
}
.avatar {
  width: 72px; height: 72px; display: grid; place-items: center;
  background: var(--primary-grad); border-radius: 50%;
  color: #fff; font-size: 28px; font-weight: 800;
}
.info { flex: 1; }
.name { font-size: 22px; font-weight: 800; color: var(--text); }
.phone { font-size: 14px; color: var(--text-dim); margin-top: 4px; }
.tags { margin-top: 10px; display: flex; gap: 10px; }
.tag { padding: 3px 12px; border-radius: 100px; font-size: 12px; font-weight: 600; }
.tag.status { background: rgba(34,197,94,0.12); color: #22c55e; }
.tag.status.banned { background: rgba(239,68,68,0.12); color: #ef4444; }
.tag.warn { background: rgba(251,114,153,0.12); color: var(--primary); }
.stats { display: flex; gap: 36px; }
.stat .num { font-size: 28px; font-weight: 800; color: var(--text); text-align: center; }
.stat .lbl { font-size: 12px; color: var(--text-muted); margin-top: 2px; text-align: center; }

/* Tabs */
.tabs { display: flex; gap: 4px; margin-bottom: 24px; }
.tabs button {
  padding: 10px 22px; border: none; border-radius: 10px; cursor: pointer;
  background: transparent; color: var(--text-muted); font-size: 14px; font-weight: 600;
  transition: all 0.2s;
}
.tabs button:hover { color: var(--text-dim); }
.tabs button.active { background: var(--bg-card); color: var(--primary); box-shadow: 0 2px 12px rgba(0,0,0,0.3); }

/* Info Grid */
.info-grid { background: var(--bg-card); border: 1px solid var(--border); border-radius: 14px; padding: 8px 28px; }
.info-row { display: flex; justify-content: space-between; padding: 14px 0; border-bottom: 1px solid var(--border); font-size: 14px; }
.info-row:last-child { border-bottom: none; }
.info-row.danger .lbl { color: #ef4444; }
.lbl { color: var(--text-muted); }
.val { color: var(--text); font-weight: 500; }

/* Watching */
.watching-list { display: flex; flex-direction: column; gap: 16px; }
.w-item { display: flex; gap: 18px; background: var(--bg-card); border: 1px solid var(--border); border-radius: 14px; padding: 16px; }
.w-item .cover { width: 80px; aspect-ratio: 3/4; border-radius: 10px; overflow: hidden; cursor: pointer; flex-shrink: 0; background: #1a1b23; }
.w-item .cover img { width: 100%; height: 100%; object-fit: cover; }
.w-info { flex: 1; display: flex; flex-direction: column; gap: 8px; }
.w-info .title { font-size: 16px; font-weight: 700; color: var(--text); cursor: pointer; }
.w-info .title:hover { color: var(--primary); }
.ep-row { display: flex; gap: 12px; font-size: 13px; color: var(--text-dim); align-items: center; }
.ep-badge { padding: 2px 10px; border-radius: 4px; background: rgba(0,212,255,0.12); color: var(--accent); font-size: 12px; }
.progress { display: flex; gap: 12px; align-items: center; margin-top: auto; }
.play-btn { padding: 6px 16px; border-radius: 8px; background: var(--primary-grad); color: #fff; font-size: 13px; font-weight: 600; cursor: pointer; }
.rm-btn { background: none; border: none; color: var(--text-muted); font-size: 13px; cursor: pointer; }
.rm-btn:hover { color: #ef4444; }

/* Comments */
.cmt-list { display: flex; flex-direction: column; gap: 12px; }
.cmt-item { background: var(--bg-card); border: 1px solid var(--border); border-radius: 14px; padding: 16px 20px; }
.cmt-head { display: flex; justify-content: space-between; margin-bottom: 8px; }
.cmt-head .drama { font-size: 14px; font-weight: 600; color: var(--primary-2); cursor: pointer; }
.cmt-head .drama:hover { color: var(--primary); }
.cmt-head .time { font-size: 12px; color: var(--text-muted); }
.cmt-body { font-size: 14px; color: var(--text); line-height: 1.6; }
.cmt-foot { display: flex; justify-content: space-between; margin-top: 10px; font-size: 12px; color: var(--text-muted); }
.cmt-foot .status.pending { color: var(--primary-2); }
.cmt-foot .status.rejected { color: #ef4444; }
.cmt-foot .status.approved { color: #22c55e; }
</style>
