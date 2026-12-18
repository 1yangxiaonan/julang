<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { adminApi } from "@/api/admin";

const users = ref<any[]>([]);
const selected = ref<Set<number>>(new Set());
const statusFilter = ref<string>("");
const loading = ref(false);

async function load() {
  loading.value = true;
  try { users.value = await adminApi.users(statusFilter.value || undefined); } catch {}
  loading.value = false;
}

onMounted(load);

function toggle(id: number) {
  if (selected.value.has(id)) selected.value.delete(id);
  else selected.value.add(id);
  selected.value = new Set(selected.value);
}
function toggleAll() {
  const selectable = users.value.filter(u => u.role !== "admin").map(u => u.id);
  if (selected.value.size === selectable.length) selected.value = new Set();
  else selected.value = new Set(selectable);
}
function isAllSelectable() {
  const list = users.value.filter(u => u.role !== "admin");
  return list.length > 0 && list.every(u => selected.value.has(u.id));
}

function fmtBanUntil(s: string | null) {
  if (!s) return "-";
  return new Date(s).toLocaleString();
}
function fmtWarn(u: any) {
  if (!u.warn_count) return "0/3";
  return `${u.warn_count}/3`;
}

async function singleBan(u: any) {
  await ElMessageBox.confirm(`确定封禁 ${u.nickname}？`, "提示", { type: "warning" });
  try { await adminApi.banUser(u.id); ElMessage.success("已封禁"); load(); } catch {}
}
async function singleUnban(u: any) {
  await ElMessageBox.confirm(`确定解封 ${u.nickname}？`, "提示");
  try { await adminApi.unbanUser(u.id); ElMessage.success("已解封"); load(); } catch {}
}
async function batchBan() {
  await ElMessageBox.confirm(`批量封禁 ${selected.value.size} 个用户？`, "提示", { type: "warning" });
  try { await adminApi.batchBanUsers([...selected.value]); ElMessage.success("已批量封禁"); selected.value.clear(); load(); } catch {}
}
async function batchUnban() {
  try { await adminApi.batchUnbanUsers([...selected.value]); ElMessage.success("已批量解封"); selected.value.clear(); load(); } catch {}
}
</script>

<template>
  <div>
    <h1 class="page-title">👥 用户管理</h1>

    <div class="toolbar">
      <div class="filters">
        <select v-model="statusFilter" class="select" @change="load">
          <option value="">全部状态</option>
          <option value="active">正常</option>
          <option value="banned">已封禁</option>
        </select>
      </div>
      <div class="batch-bar" v-if="selected.size > 0">
        <span>已选 {{ selected.size }} 个</span>
        <button class="btn-danger" @click="batchBan">批量封禁</button>
        <button class="btn-primary" @click="batchUnban">批量解封</button>
      </div>
    </div>

    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th style="width:40px"><input type="checkbox" :checked="isAllSelectable()" @change="toggleAll" /></th>
            <th>ID</th><th>昵称</th><th>邮箱/手机</th><th>角色</th>
            <th>状态</th><th>警告</th><th>封禁到期</th><th>封禁原因</th><th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in users" :key="u.id" :class="{ banned: u.status === 'banned', selected: selected.has(u.id) }">
            <td><input type="checkbox" :disabled="u.role === 'admin'" :checked="selected.has(u.id)" @change="toggle(u.id)" /></td>
            <td>{{ u.id }}</td>
            <td>{{ u.nickname }}</td>
            <td class="dim">{{ u.email }}<br />{{ u.phone }}</td>
            <td><span class="badge" :class="u.role">{{ u.role === 'admin' ? '管理员' : '用户' }}</span></td>
            <td>
              <span class="status" :class="u.status === 'banned' ? 'danger' : 'ok'">
                {{ u.status === 'banned' ? '已封禁' : '正常' }}
              </span>
            </td>
            <td>
              <span class="warn-count" :class="{ danger: u.warn_count >= 3, warn: u.warn_count > 0 && u.warn_count < 3 }">
                {{ fmtWarn(u) }}
              </span>
            </td>
            <td class="dim">{{ fmtBanUntil(u.banned_until) }}</td>
            <td class="dim" :title="u.ban_reason">{{ u.ban_reason?.slice(0, 30) || "-" }}</td>
            <td>
              <button v-if="u.status !== 'banned' && u.role !== 'admin'" class="btn-danger-sm" @click="singleBan(u)">封禁</button>
              <button v-else-if="u.status === 'banned'" class="btn-primary-sm" @click="singleUnban(u)">解封</button>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-if="users.length === 0 && !loading" class="empty">暂无数据</div>
    </div>
  </div>
</template>

<style scoped>
.page-title { font-size: 22px; font-weight: 800; color: #fff; margin: 0 0 20px; }

.toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; gap: 12px; flex-wrap: wrap; }
.filters { display: flex; gap: 8px; }
.select {
  background: #15161c; border: 1px solid rgba(255,255,255,0.08); border-radius: 8px;
  padding: 8px 14px; color: #c4c7cc; font-size: 13px;
}
.batch-bar {
  display: flex; gap: 8px; align-items: center;
  background: rgba(167,139,250,0.1); border: 1px solid rgba(167,139,250,0.25);
  padding: 6px 10px; border-radius: 10px; font-size: 13px; color: #A78BFA;
}
.btn-danger, .btn-primary { padding: 6px 12px; border-radius: 6px; border: none; cursor: pointer; font-size: 12px; font-weight: 600; }
.btn-danger { background: #ef4444; color: #fff; }
.btn-danger:hover { background: #dc2626; }
.btn-primary { background: #22c55e; color: #fff; }
.btn-primary:hover { background: #16a34a; }

.table-wrap { background: #15161c; border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.05); }
.table { width: 100%; border-collapse: collapse; font-size: 13px; }
.table th { text-align: left; padding: 12px 14px; color: #6b6f7a; font-weight: 600; background: #1a1b23; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; }
.table td { padding: 12px 14px; color: #c4c7cc; border-top: 1px solid rgba(255,255,255,0.04); }
.table tr:hover td { background: rgba(255,255,255,0.02); }
.table tr.banned td { background: rgba(239,68,68,0.06); }
.table tr.selected td { background: rgba(167,139,250,0.06); }
.dim { color: #555; font-size: 12px; }
.badge { padding: 3px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; }
.badge.admin { background: rgba(99,102,241,0.15); color: #a5b4fc; }
.badge.user { background: rgba(255,255,255,0.05); color: #8b8d98; }
.status { padding: 3px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; }
.status.ok { background: rgba(34,197,94,0.12); color: #22c55e; }
.status.danger { background: rgba(239,68,68,0.12); color: #ef4444; }
.warn-count { padding: 3px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; background: rgba(255,255,255,0.04); color: #8b8d98; }
.warn-count.warn { background: rgba(167,139,250,0.12); color: #A78BFA; }
.warn-count.danger { background: rgba(239,68,68,0.12); color: #ef4444; }

.btn-danger-sm, .btn-primary-sm { padding: 5px 12px; border-radius: 6px; border: none; cursor: pointer; font-size: 12px; font-weight: 600; }
.btn-danger-sm { background: rgba(239,68,68,0.12); color: #ef4444; }
.btn-danger-sm:hover { background: rgba(239,68,68,0.25); }
.btn-primary-sm { background: rgba(34,197,94,0.12); color: #22c55e; }
.btn-primary-sm:hover { background: rgba(34,197,94,0.25); }
.empty { padding: 40px; text-align: center; color: #555; font-size: 14px; }
</style>
