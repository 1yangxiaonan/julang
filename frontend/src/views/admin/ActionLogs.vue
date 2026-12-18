<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { adminApi, type AdminActionLog } from "@/api/admin";

const items = ref<AdminActionLog[]>([]);
const total = ref(0);
const page = ref(1);
const size = ref(50);
const keyword = ref("");
const action = ref("");

const ACTION_LABELS: Record<string, string> = {
  "drama.create": "剧集创建", "drama.update": "剧集更新", "drama.delete": "剧集删除",
  "drama.publish": "剧集上架", "drama.offline": "剧集下架",
  "drama.batch_publish": "批量上架", "drama.batch_offline": "批量下架", "drama.batch_delete": "批量删除",
  "user.ban": "封禁用户", "user.unban": "解封用户",
  "user.batch_ban": "批量封禁", "user.batch_unban": "批量解封",
  "comment.approve": "评论通过", "comment.reject": "评论驳回", "comment.hide": "评论隐藏", "comment.delete": "评论删除",
  "comment.batch_approve": "批量通过", "comment.batch_reject": "批量驳回", "comment.batch_delete": "批量删除",
  "sensitive_word.create": "敏感词创建", "sensitive_word.update": "敏感词更新", "sensitive_word.delete": "敏感词删除",
  "sensitive_word.toggle": "敏感词开关",
  "sensitive_word.batch_enable": "批量启用", "sensitive_word.batch_disable": "批量禁用", "sensitive_word.batch_delete": "批量删除",
};

const ACTION_COLORS: Record<string, string> = {
  "create": "#22c55e", "publish": "#22c55e", "approve": "#22c55e", "enable": "#22c55e", "unban": "#22c55e",
  "delete": "#ef4444", "reject": "#ef4444", "ban": "#ef4444",
  "update": "#A78BFA", "offline": "#A78BFA", "hide": "#A78BFA", "toggle": "#A78BFA", "disable": "#A78BFA",
};

function actionColor(a: string) {
  for (const k of Object.keys(ACTION_COLORS)) if (a.includes(k)) return ACTION_COLORS[k];
  return "#8b8d98";
}
function actionLabel(a: string) { return ACTION_LABELS[a] || a; }
function batchLabel(ids: number[] | null) {
  if (!ids || ids.length === 0) return "-";
  return ids.length > 3 ? `[${ids[0]}, ${ids[1]}, ... +${ids.length - 2}]` : `[${ids.join(", ")}]`;
}

async function load() {
  try {
    const data = await adminApi.actionLogs({ page: page.value, size: size.value, keyword: keyword.value || undefined, action: action.value || undefined });
    items.value = data.items; total.value = data.total;
  } catch {}
}
onMounted(load);
</script>

<template>
  <div>
    <h1 class="page-title">📝 操作日志</h1>

    <div class="toolbar">
      <input v-model="keyword" class="search" placeholder="搜索详情 / 操作类型" @keyup.enter="page=1; load()" />
      <select v-model="action" class="select" @change="page=1; load()">
        <option value="">全部操作类型</option>
        <option value="comment.approve">评论通过</option>
        <option value="comment.reject">评论驳回</option>
        <option value="comment.batch_approve">批量通过</option>
        <option value="user.ban">封禁用户</option>
        <option value="drama.publish">剧集上架</option>
        <option value="sensitive_word.create">敏感词创建</option>
      </select>
      <button class="btn-sm" @click="page=1; load()">刷新</button>
    </div>

    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>时间</th><th>管理员</th><th>操作</th><th>对象</th><th>目标 ID</th><th>批量 IDs</th><th>IP</th><th>详情</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="l in items" :key="l.id">
            <td class="dim">{{ new Date(l.created_at).toLocaleString() }}</td>
            <td>{{ l.admin_nickname }} <span class="dim">#{{ l.admin_id }}</span></td>
            <td><span class="action-pill" :style="{ background: actionColor(l.action) + '22', color: actionColor(l.action), borderColor: actionColor(l.action) + '44' }">{{ actionLabel(l.action) }}</span></td>
            <td class="dim">{{ l.target_type || "-" }}</td>
            <td>{{ l.target_id ?? "-" }}</td>
            <td class="dim mono">{{ batchLabel(l.target_ids) }}</td>
            <td class="dim mono">{{ l.ip_address || "-" }}</td>
            <td class="dim detail-cell" :title="l.detail || ''">{{ l.detail?.slice(0, 40) || "-" }}</td>
          </tr>
          <tr v-if="items.length === 0"><td colspan="8" class="empty">暂无日志</td></tr>
        </tbody>
      </table>
    </div>

    <div class="pagination">
      <span class="total">共 {{ total }} 条</span>
      <button :disabled="page <= 1" class="btn-sm" @click="page--; load()">上一页</button>
      <span class="page-num">{{ page }}</span>
      <button :disabled="page * size >= total" class="btn-sm" @click="page++; load()">下一页</button>
    </div>
  </div>
</template>

<style scoped>
.page-title { font-size: 22px; font-weight: 800; color: #fff; margin: 0 0 20px; }
.toolbar { display: flex; gap: 10px; margin-bottom: 14px; }
.search, .select {
  background: #15161c; border: 1px solid rgba(255,255,255,0.08); border-radius: 8px;
  padding: 7px 14px; color: #c4c7cc; font-size: 13px;
}
.btn-sm { padding: 5px 12px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.1); background: transparent; color: #c4c7cc; cursor: pointer; font-size: 12px; }
.btn-sm:hover:not(:disabled) { border-color: rgba(255,255,255,0.3); color: #fff; }
.btn-sm:disabled { opacity: 0.3; cursor: not-allowed; }

.table-wrap { background: #15161c; border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.05); }
.table { width: 100%; border-collapse: collapse; font-size: 13px; }
.table th { text-align: left; padding: 12px 14px; color: #6b6f7a; font-weight: 600; background: #1a1b23; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; }
.table td { padding: 12px 14px; color: #c4c7cc; border-top: 1px solid rgba(255,255,255,0.04); max-width: 200px; }
.table tr:hover td { background: rgba(255,255,255,0.02); }
.dim { color: #555; font-size: 12px; }
.mono { font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px; }
.detail-cell { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.action-pill { padding: 3px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; border: 1px solid; }
.empty { padding: 40px; text-align: center; color: #555; }

.pagination { display: flex; gap: 10px; align-items: center; margin-top: 14px; justify-content: flex-end; }
.total { font-size: 12px; color: #6b6f7a; }
.page-num { font-size: 13px; color: #c4c7cc; }
</style>
