<script setup lang="ts">
import { ref, onMounted } from "vue";
import { ElMessage, ElMessageBox, ElDialog, ElForm, ElFormItem, ElInput } from "element-plus";
import { adminApi } from "@/api/admin";

const dramas = ref<any[]>([]);
const selected = ref<Set<number>>(new Set());
const editing = ref<any>(null);
const showDialog = ref(false);

const emptyForm = () => ({ id: 0, title: "", original_title: "", cover_url: "", description: "", category: "", episodes_count: 0 });
const form = ref(emptyForm());

async function load() {
  try { dramas.value = await adminApi.dramas(); } catch {}
}
onMounted(load);

function toggle(id: number) {
  if (selected.value.has(id)) selected.value.delete(id); else selected.value.add(id);
  selected.value = new Set(selected.value);
}
function toggleAll() {
  if (selected.value.size === dramas.value.length) selected.value = new Set();
  else selected.value = new Set(dramas.value.map((d: any) => d.id));
}

function openEdit(d: any = null) {
  editing.value = d;
  form.value = d ? { ...d } : emptyForm();
  showDialog.value = true;
}
async function saveDrama() {
  try {
    if (form.value.id) await adminApi.updateDrama(form.value.id, form.value);
    else await adminApi.createDrama(form.value);
    showDialog.value = false;
    ElMessage.success("保存成功");
    load();
  } catch {}
}

async function publish(d: any) { try { await adminApi.publishDrama(d.id); ElMessage.success("已上架"); load(); } catch {} }
async function offline(d: any) { try { await adminApi.offlineDrama(d.id); ElMessage.success("已下架"); load(); } catch {} }
async function remove(d: any) {
  await ElMessageBox.confirm(`删除 ${d.title}？`, "提示", { type: "warning" });
  try { await adminApi.deleteDrama(d.id); ElMessage.success("已删除"); load(); } catch {}
}
async function batchPublish() { try { await adminApi.batchPublish([...selected.value]); ElMessage.success("已批量上架"); selected.value.clear(); load(); } catch {} }
async function batchOffline() { try { await adminApi.batchOffline([...selected.value]); ElMessage.success("已批量下架"); selected.value.clear(); load(); } catch {} }
async function batchDelete() {
  await ElMessageBox.confirm(`批量删除 ${selected.value.size} 个剧集？`, "提示", { type: "warning" });
  try { await adminApi.batchDeleteDramas([...selected.value]); ElMessage.success("已批量删除"); selected.value.clear(); load(); } catch {}
}
</script>

<template>
  <div>
    <h1 class="page-title">🎬 剧集管理</h1>

    <div class="toolbar">
      <button class="btn-primary" @click="openEdit()">+ 新建剧集</button>
      <div v-if="selected.size > 0" class="batch-bar">
        <span>已选 {{ selected.size }}</span>
        <button class="btn-sm ok" @click="batchPublish">批量上架</button>
        <button class="btn-sm" @click="batchOffline">批量下架</button>
        <button class="btn-sm danger" @click="batchDelete">批量删除</button>
      </div>
    </div>

    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th><input type="checkbox" @change="toggleAll" /></th>
            <th>ID</th><th>标题</th><th>分类</th><th>集数</th><th>热度</th><th>状态</th><th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in dramas" :key="d.id">
            <td><input type="checkbox" :checked="selected.has(d.id)" @change="toggle(d.id)" /></td>
            <td>{{ d.id }}</td>
            <td>{{ d.title }}</td>
            <td class="dim">{{ d.category || "-" }}</td>
            <td>{{ d.episodes_count }}</td>
            <td>{{ d.hot_score }}</td>
            <td><span class="status" :class="d.status">{{ d.status === 'published' ? '已上架' : '草稿' }}</span></td>
            <td class="actions">
              <button class="btn-sm" @click="openEdit(d)">编辑</button>
              <button v-if="d.status === 'published'" class="btn-sm" @click="offline(d)">下架</button>
              <button v-else class="btn-sm ok" @click="publish(d)">上架</button>
              <button class="btn-sm danger" @click="remove(d)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 新建/编辑弹窗 -->
    <el-dialog v-model="showDialog" :title="editing ? '编辑剧集' : '新建剧集'" width="560px" class="dark-dialog">
      <el-form :model="form" label-width="90px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="副标题"><el-input v-model="form.original_title" /></el-form-item>
        <el-form-item label="封面URL"><el-input v-model="form.cover_url" /></el-form-item>
        <el-form-item label="分类"><el-input v-model="form.category" placeholder="如：都市 / 古装" /></el-form-item>
        <el-form-item label="集数"><el-input-number v-model="form.episodes_count" :min="0" /></el-form-item>
        <el-form-item label="简介"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <button class="btn-sm" @click="showDialog = false">取消</button>
        <button class="btn-sm ok" @click="saveDrama">保存</button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page-title { font-size: 22px; font-weight: 800; color: #fff; margin: 0 0 20px; }
.toolbar { display: flex; gap: 10px; margin-bottom: 14px; align-items: center; }
.batch-bar { display: flex; gap: 8px; align-items: center; padding: 6px 12px; border-radius: 8px; background: rgba(167,139,250,0.1); color: #A78BFA; font-size: 13px; }
.btn-primary { padding: 8px 18px; border-radius: 8px; border: none; cursor: pointer; background: linear-gradient(135deg, #FB7299, #A78BFA); color: #fff; font-size: 13px; font-weight: 600; }
.btn-sm { padding: 5px 12px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.1); background: transparent; color: #c4c7cc; cursor: pointer; font-size: 12px; }
.btn-sm:hover { border-color: rgba(255,255,255,0.3); color: #fff; }
.btn-sm.ok { border-color: rgba(34,197,94,0.4); color: #22c55e; }
.btn-sm.ok:hover { background: rgba(34,197,94,0.1); }
.btn-sm.danger { border-color: rgba(239,68,68,0.4); color: #ef4444; }
.btn-sm.danger:hover { background: rgba(239,68,68,0.1); }

.table-wrap { background: #15161c; border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.05); }
.table { width: 100%; border-collapse: collapse; font-size: 13px; }
.table th { text-align: left; padding: 12px 14px; color: #6b6f7a; font-weight: 600; background: #1a1b23; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; }
.table td { padding: 12px 14px; color: #c4c7cc; border-top: 1px solid rgba(255,255,255,0.04); }
.table tr:hover td { background: rgba(255,255,255,0.02); }
.dim { color: #555; }
.status { padding: 3px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; }
.status.published { background: rgba(34,197,94,0.12); color: #22c55e; }
.status.draft { background: rgba(255,255,255,0.05); color: #8b8d98; }
.actions { display: flex; gap: 6px; }

/* Element Plus 弹窗暗色 */
:deep(.el-dialog) { background: #15161c; }
:deep(.el-dialog__header) { border-bottom: 1px solid rgba(255,255,255,0.05); }
:deep(.el-dialog__title) { color: #fff; }
:deep(.el-dialog__body) { color: #c4c7cc; }
:deep(.el-dialog__footer) { border-top: 1px solid rgba(255,255,255,0.05); }
:deep(.el-form-item__label) { color: #6b6f7a; }
:deep(.el-input__wrapper), :deep(.el-input-number) { background: #1a1b23; box-shadow: 0 0 0 1px rgba(255,255,255,0.06) inset; }
:deep(.el-input__inner) { color: #c4c7cc; }
</style>
