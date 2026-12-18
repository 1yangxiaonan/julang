<script setup lang="ts">
import { ref, onMounted } from "vue";
import { ElMessage, ElDialog } from "element-plus";
import { adminApi } from "@/api/admin";

const list = ref<any[]>([]);
const selected = ref<Set<number>>(new Set());
const editing = ref<any>(null);
const showDialog = ref(false);
const form = ref({ id: 0, word: "", level: 2, category: "", enabled: true });

async function load() { try { list.value = await adminApi.sensitiveWords(); } catch {} }
onMounted(load);

function toggle(id: number) {
  if (selected.value.has(id)) selected.value.delete(id); else selected.value.add(id);
  selected.value = new Set(selected.value);
}
function toggleAll() {
  if (selected.value.size === list.value.length) selected.value = new Set();
  else selected.value = new Set(list.value.map((w: any) => w.id));
}

function openEdit(w: any = null) {
  editing.value = w;
  form.value = w ? { ...w } : { id: 0, word: "", level: 2, category: "", enabled: true };
  showDialog.value = true;
}

async function save() {
  try {
    if (form.value.id) await adminApi.updateSensitiveWord(form.value.id, form.value);
    else await adminApi.createSensitiveWord(form.value);
    showDialog.value = false;
    ElMessage.success("保存成功");
    load();
  } catch {}
}

async function toggleEnabled(w: any) {
  try { await adminApi.toggleSensitiveWord(w.id); ElMessage.success(w.enabled ? "已禁用" : "已启用"); load(); } catch {}
}
async function remove(w: any) {
  try { await adminApi.deleteSensitiveWord(w.id); ElMessage.success("已删除"); load(); } catch {}
}
async function batchEnable() { try { await adminApi.batchEnableSw([...selected.value]); ElMessage.success("已批量启用"); selected.value.clear(); load(); } catch {} }
async function batchDisable() { try { await adminApi.batchDisableSw([...selected.value]); ElMessage.success("已批量禁用"); selected.value.clear(); load(); } catch {} }
async function batchDelete() { try { await adminApi.batchDeleteSw([...selected.value]); ElMessage.success("已批量删除"); selected.value.clear(); load(); } catch {} }
</script>

<template>
  <div>
    <h1 class="page-title">🔒 敏感词库</h1>

    <div class="toolbar">
      <button class="btn-primary" @click="openEdit()">+ 新建敏感词</button>
      <div v-if="selected.size > 0" class="batch-bar">
        <span>已选 {{ selected.size }}</span>
        <button class="btn-sm ok" @click="batchEnable">批量启用</button>
        <button class="btn-sm" @click="batchDisable">批量禁用</button>
        <button class="btn-sm danger" @click="batchDelete">批量删除</button>
      </div>
    </div>

    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th><input type="checkbox" @change="toggleAll" /></th>
            <th>ID</th><th>敏感词</th><th>等级</th><th>分类</th><th>状态</th><th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="w in list" :key="w.id">
            <td><input type="checkbox" :checked="selected.has(w.id)" @change="toggle(w.id)" /></td>
            <td>{{ w.id }}</td>
            <td class="word">「{{ w.word }}」</td>
            <td><span class="level" :class="w.level === 1 ? 'l1' : 'l2'">{{ w.level === 1 ? '🚫 L1 违禁' : '⚠️ L2 疑似' }}</span></td>
            <td class="dim">{{ w.category || "-" }}</td>
            <td><span class="status" :class="w.enabled ? 'on' : 'off'">{{ w.enabled ? '✅ 启用' : '⏸ 禁用' }}</span></td>
            <td class="actions">
              <button class="btn-sm" @click="openEdit(w)">编辑</button>
              <button class="btn-sm" @click="toggleEnabled(w)">{{ w.enabled ? '禁用' : '启用' }}</button>
              <button class="btn-sm danger" @click="remove(w)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <el-dialog v-model="showDialog" :title="editing ? '编辑敏感词' : '新建敏感词'" width="420px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="敏感词"><el-input v-model="form.word" /></el-form-item>
        <el-form-item label="等级">
          <el-select v-model="form.level">
            <el-option :value="1" label="L1 违禁词（自动拦截 + 累计封禁）" />
            <el-option :value="2" label="L2 疑似词（提交人工审核）" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类"><el-input v-model="form.category" placeholder="如：色情 / 辱骂" /></el-form-item>
      </el-form>
      <template #footer>
        <button class="btn-sm" @click="showDialog = false">取消</button>
        <button class="btn-sm ok" @click="save">保存</button>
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
.btn-sm.danger { border-color: rgba(239,68,68,0.4); color: #ef4444; }

.table-wrap { background: #15161c; border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.05); }
.table { width: 100%; border-collapse: collapse; font-size: 13px; }
.table th { text-align: left; padding: 12px 14px; color: #6b6f7a; font-weight: 600; background: #1a1b23; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; }
.table td { padding: 12px 14px; color: #c4c7cc; border-top: 1px solid rgba(255,255,255,0.04); }
.table tr:hover td { background: rgba(255,255,255,0.02); }
.dim { color: #555; font-size: 12px; }
.word { font-family: monospace; color: #A78BFA; }
.level { padding: 3px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; }
.level.l1 { background: rgba(239,68,68,0.12); color: #ef4444; }
.level.l2 { background: rgba(167,139,250,0.12); color: #A78BFA; }
.status { padding: 3px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; }
.status.on { background: rgba(34,197,94,0.12); color: #22c55e; }
.status.off { background: rgba(255,255,255,0.05); color: #8b8d98; }
.actions { display: flex; gap: 6px; }

:deep(.el-dialog) { background: #15161c; }
:deep(.el-dialog__title) { color: #fff; }
:deep(.el-form-item__label) { color: #6b6f7a; }
:deep(.el-input__wrapper), :deep(.el-select) { background: #1a1b23; box-shadow: 0 0 0 1px rgba(255,255,255,0.06) inset; }
:deep(.el-input__inner), :deep(.el-select__selected-item) { color: #c4c7cc; }
</style>
