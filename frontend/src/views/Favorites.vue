<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { favoritesApi } from "@/api/misc";

const router = useRouter();
const favs = ref<any[]>([]);
const loading = ref(true);

onMounted(async () => {
  try { favs.value = await favoritesApi.list(); } catch { ElMessage.error("请先登录"); router.push("/login"); }
  loading.value = false;
});

function go(id: number) { router.push(`/dramas/${id}`); }
async function remove(dramaId: number) {
  try { await favoritesApi.remove(dramaId); favs.value = favs.value.filter(f => f.drama_id !== dramaId); ElMessage.success("已取消"); } catch {}
}
</script>

<template>
  <div class="list-page">
    <h1 class="page-title">⭐ 我的收藏</h1>

    <div v-if="loading" class="loading">加载中…</div>
    <div v-else-if="favs.length === 0" class="empty">还没有收藏，去追剧吧 🎬</div>

    <div v-else class="grid">
      <div v-for="f in favs" :key="f.drama_id" class="card">
        <div class="cover" @click="go(f.drama_id)">
          <img v-if="f.cover_url" :src="f.cover_url" :alt="f.title" />
          <div v-else class="cover-fallback">{{ f.title.charAt(0) }}</div>
        </div>
        <div class="title">{{ f.title }}</div>
        <div class="card-actions">
          <span class="ep-count">{{ f.episodes_count }} 集</span>
          <button class="rm-btn" @click="remove(f.drama_id)">取消收藏</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.list-page { max-width: 1200px; margin: 0 auto; padding: 24px; }
.page-title { font-size: 24px; font-weight: 800; color: #fff; margin: 8px 0 24px; }
.loading, .empty { padding: 80px; text-align: center; color: #555; }

.grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 20px; }
.card { background: #15161c; border-radius: 14px; overflow: hidden; }
.cover { cursor: pointer; position: relative; aspect-ratio: 3/4; background: #1a1b23; }
.cover img { width: 100%; height: 100%; object-fit: cover; }
.cover-fallback { position: absolute; inset: 0; display: grid; place-items: center; background: linear-gradient(135deg, #FB7299, #A78BFA); color: #fff; font-size: 40px; font-weight: 800; }
.title { padding: 10px 14px 4px; font-size: 14px; font-weight: 700; color: #fff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.card-actions { display: flex; justify-content: space-between; align-items: center; padding: 0 14px 12px; }
.ep-count { font-size: 12px; color: #6b6f7a; }
.rm-btn { background: none; border: none; color: #ef4444; font-size: 12px; cursor: pointer; }
.rm-btn:hover { text-decoration: underline; }
</style>
