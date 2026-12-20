<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { adminApi } from "@/api/admin";

const statusTab = ref<string>("approved");
const comments = ref<any[]>([]);
const selected = ref<Set<number>>(new Set());
const keyword = ref("");
const stats = ref({ pending: 0, approved: 0, rejected: 0 });

async function load() {
  try {
    const s = await adminApi.stats();
    stats.value = { pending: s.comment_pending, approved: s.comment_approved, rejected: s.comment_rejected };
    const data = await adminApi.comments({ status: statusTab.value, keyword: keyword.value || undefined, limit: 200 });
    comments.value = data.items;
    selected.value.clear();
  } catch {}
}
onMounted(load);

const tabs = [
  { key: "pending", label: "⏳ 待审", count: computed(() => stats.value.pending), cls: "warn" },
  { key: "approved", label: "✅ 已过", count: computed(() => stats.value.approved), cls: "ok" },
  { key: "rejected", label: "❌ 已拒", count: computed(() => stats.value.rejected), cls: "bad" },
];

function toggle(id: number) {
  if (selected.value.has(id)) selected.value.delete(id); else selected.value.add(id);
  selected.value = new Set(selected.value);
}
function toggleAll() {
  if (selected.value.size === comments.value.length) selected.value = new Set();
  else selected.value = new Set(comments.value.map(c => c.id));
}

async function single(cid: number, action: "approve" | "reject" | "hide" | "delete") {
  try {
    if (action === "approve") await adminApi.approveComment(cid);
    if (action === "reject") await adminApi.rejectComment(cid);
    if (action === "hide") await adminApi.hideComment(cid);
    if (action === "delete") { await ElMessageBox.confirm("删除评论？", "提示", { type: "warning" }); await adminApi.deleteComment(cid); }
    ElMessage.success("操作成功");
    load();
  } catch {}
}
async function batch(action: "approve" | "reject" | "delete") {
  const ids = [...selected.value];
  if (ids.length === 0) return;
  try {
    if (action === "approve") await adminApi.batchApproveComments(ids);
    if (action === "reject") await adminApi.batchRejectComments(ids);
    if (action === "delete") { await ElMessageBox.confirm(`批量删除 ${ids.length} 条？`, "提示", { type: "warning" }); await adminApi.batchDeleteComments(ids); }
    ElMessage.success("批量操作成功");
    load();
  } catch {}
}
</script>

<template>
  <div>
    <h1 class="page-title">💬 评论管理</h1>

    <div class="tabs">
      <button
        v-for="t in tabs" :key="t.key"
        class="tab" :class="t.cls + (statusTab === t.key ? ' active' : '')"
        @click="statusTab = t.key; load()"
      >{{ t.label }} <span class="count">{{ t.count }}</span></button>
    </div>

    <div class="toolbar">
      <input v-model="keyword" class="search" placeholder="搜索内容…" @keyup.enter="load" />
      <button class="btn-sm" @click="load">搜索</button>
      <button v-if="keyword" class="btn-sm" @click="keyword = ''; load()">清除</button>
      <div v-if="selected.size > 0" class="batch-bar">
        <span>已选 {{ selected.size }}</span>
        <button class="btn-sm ok" @click="batch('approve')">批量通过</button>
        <button class="btn-sm danger" @click="batch('reject')">批量驳回</button>
        <button class="btn-sm danger" @click="batch('delete')">批量删除</button>
      </div>
    </div>

    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th style="width:36px"><input type="checkbox" :checked="comments.length > 0 && selected.size === comments.length" @change="toggleAll" /></th>
            <th>ID</th><th>内容</th><th>剧集</th><th>时间</th><th>隐藏</th><th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="c in comments" :key="c.id" :class="{ selected: selected.has(c.id) }">
            <td><input type="checkbox" :checked="selected.has(c.id)" @change="toggle(c.id)" /></td>
            <td>{{ c.id }}</td>
            <td class="content">{{ c.content }}</td>
            <td class="dim">#{{ c.drama_id }}</td>
            <td class="dim">{{ new Date(c.created_at).toLocaleString() }}</td>
            <td>{{ c.is_hidden ? '✅' : '' }}</td>
            <td class="actions">
              <button class="btn-sm ok" @click="single(c.id, 'approve')">通过</button>
              <button class="btn-sm danger" @click="single(c.id, 'reject')">驳回</button>
              <button class="btn-sm" @click="single(c.id, 'hide')">隐藏</button>
              <button class="btn-sm danger" @click="single(c.id, 'delete')">删除</button>
            </td>
          </tr>
          <tr v-if="comments.length === 0"><td colspan="7" class="empty">暂无数据</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.page-title { font-size: 22px; font-weight: 800; color: #fff; margin: 0 0 20px; }
.tabs { display: flex; gap: 8px; margin-bottom: 16px; }
.tab { padding: 8px 16px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.08); background: transparent; color: #8b8d98; cursor: pointer; font-size: 13px; font-weight: 600; }
.tab .count { margin-left: 6px; padding: 1px 8px; border-radius: 10px; font-size: 11px; }
.tab.warn.active { background: rgba(167,139,250,0.15); color: #A78BFA; border-color: rgba(167,139,250,0.3); }
.tab.warn .count { background: rgba(167,139,250,0.2); }
.tab.ok.active { background: rgba(34,197,94,0.15); color: #22c55e; border-color: rgba(34,197,94,0.3); }
.tab.ok .count { background: rgba(34,197,94,0.2); }
.tab.bad.active { background: rgba(239,68,68,0.15); color: #ef4444; border-color: rgba(239,68,68,0.3); }
.tab.bad .count { background: rgba(239,68,68,0.2); }

.toolbar { display: flex; gap: 8px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }
.search { background: #15161c; border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 7px 14px; color: #c4c7cc; font-size: 13px; min-width: 240px; }
.btn-sm { padding: 5px 12px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.1); background: transparent; color: #c4c7cc; cursor: pointer; font-size: 12px; }
.btn-sm:hover { border-color: rgba(255,255,255,0.3); color: #fff; }
.btn-sm.ok { border-color: rgba(34,197,94,0.4); color: #22c55e; }
.btn-sm.ok:hover { background: rgba(34,197,94,0.1); }
.btn-sm.danger { border-color: rgba(239,68,68,0.4); color: #ef4444; }
.btn-sm.danger:hover { background: rgba(239,68,68,0.1); }
.batch-bar { display: flex; gap: 8px; align-items: center; padding: 6px 12px; border-radius: 8px; background: rgba(167,139,250,0.1); color: #A78BFA; font-size: 13px; }

.table-wrap { background: #15161c; border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.05); }
.table { width: 100%; border-collapse: collapse; font-size: 13px; }
.table th { text-align: left; padding: 12px 14px; color: #6b6f7a; font-weight: 600; background: #1a1b23; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; }
.table td { padding: 12px 14px; color: #c4c7cc; border-top: 1px solid rgba(255,255,255,0.04); vertical-align: top; }
.table tr:hover td { background: rgba(255,255,255,0.02); }
.table tr.selected td { background: rgba(167,139,250,0.06); }
.table td.content { max-width: 320px; word-break: break-all; line-height: 1.6; }
.table td.dim { color: #555; font-size: 12px; }
.actions { display: flex; gap: 6px; flex-wrap: wrap; }
.empty { padding: 40px; text-align: center; color: #555; }
</style>
