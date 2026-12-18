<script setup lang="ts">
import { RouterLink, RouterView, useRouter } from "vue-router";
import { ElMessageBox, ElMessage } from "element-plus";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const auth = useAuthStore();

const nav = [
  { to: "/admin/dashboard", label: "仪表盘", icon: "📊" },
  { to: "/admin/dramas", label: "剧集管理", icon: "🎬" },
  { to: "/admin/users", label: "用户管理", icon: "👥" },
  { to: "/admin/comments", label: "评论管理", icon: "💬" },
  { to: "/admin/sensitive-words", label: "敏感词库", icon: "🔒" },
  { to: "/admin/action-logs", label: "操作日志", icon: "📝" },
];

async function onLogout() {
  await ElMessageBox.confirm("确定退出登录？", "提示", { type: "warning" });
  auth.logout();
  ElMessage.success("已退出");
  router.push("/");
}
</script>

<template>
  <div class="admin-wrap">
    <!-- 顶栏：跳前台 -->
    <header class="admin-topbar">
      <div class="topbar-left">
        <span class="topbar-badge">🛡️ ADMIN</span>
        <span class="topbar-title">剧浪 Julang 管理后台</span>
      </div>
      <div class="topbar-right">
        <RouterLink to="/" class="to-frontend">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>
          查看前台
        </RouterLink>
      </div>
    </header>

    <aside class="sidebar">
      <RouterLink to="/" class="brand">
        <span class="brand-mark">剧</span>
        <span>剧浪 Julang</span>
      </RouterLink>
      <nav class="nav">
        <RouterLink v-for="n in nav" :key="n.to" :to="n.to" class="nav-item" active-class="active">
          <span class="nav-icon">{{ n.icon }}</span>
          <span>{{ n.label }}</span>
        </RouterLink>
      </nav>
      <div class="sidebar-footer">
        <div class="admin-info">
          <span class="a-avatar">{{ auth.user?.nickname?.charAt(0).toUpperCase() }}</span>
          <div class="a-name">
            <div class="a-nick">{{ auth.user?.nickname }}</div>
            <div class="a-role">超级管理员</div>
          </div>
        </div>
        <button class="logout" @click="onLogout">退出</button>
      </div>
    </aside>

    <div class="content">
      <div class="content-inner">
        <RouterView />
      </div>
    </div>
  </div>
</template>

<style scoped>
.admin-wrap { display: flex; min-height: 100vh; background: #07080d; }

/* Admin 顶部跳转栏 */
.admin-topbar {
  position: fixed; top: 0; left: 220px; right: 0; z-index: 50;
  height: 52px;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 24px;
  background: rgba(7, 8, 13, 0.9);
  backdrop-filter: blur(16px);
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
.topbar-left { display: flex; align-items: center; gap: 10px; }
.topbar-badge {
  font-size: 11px; font-weight: 800; letter-spacing: 1px;
  padding: 3px 10px; border-radius: 6px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6); color: #fff;
}
.topbar-title { font-size: 13px; font-weight: 600; color: #989aa8; }
.to-frontend {
  display: inline-flex; align-items: center; gap: 6px;
  font-size: 12px; font-weight: 600; color: #989aa8;
  padding: 6px 14px; border-radius: 8px; text-decoration: none;
  background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08);
  transition: all 0.15s;
}
.to-frontend:hover { color: #fff; background: rgba(255,255,255,0.08); border-color: rgba(255,255,255,0.2); }

.sidebar {
  width: 220px; flex-shrink: 0;
  background: #0f1118; border-right: 1px solid rgba(255,255,255,0.05);
  display: flex; flex-direction: column;
  padding: 0;
  position: fixed; top: 0; left: 0; bottom: 0; z-index: 55;
}
.content { flex: 1; margin-left: 220px; margin-top: 52px; }
.content-inner { padding: 28px 36px; max-width: 1400px; }
.brand {
  display: flex; align-items: center; gap: 10px;
  padding: 20px 24px; font-size: 16px; font-weight: 800; color: #fff;
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
.brand-mark { width: 32px; height: 32px; display: grid; place-items: center; background: linear-gradient(135deg, #FB7299, #A78BFA); border-radius: 8px; color: #fff; font-size: 15px; font-weight: 800; }

.nav { padding: 16px 10px; display: flex; flex-direction: column; gap: 2px; }
.nav-item {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 14px; border-radius: 8px; font-size: 14px;
  color: #8b8d98; transition: 0.15s; margin-bottom: 2px;
}
.nav-item:hover { color: #fff; background: rgba(255,255,255,0.04); }
.nav-item.active { color: #fff; background: linear-gradient(135deg, rgba(251,114,153,0.15), rgba(167,139,250,0.1)); }
.nav-icon { font-size: 16px; }

.sidebar-footer { margin-top: auto; padding: 16px; border-top: 1px solid rgba(255,255,255,0.05); }
.admin-info { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.a-avatar { width: 32px; height: 32px; display: grid; place-items: center; background: linear-gradient(135deg, #FB7299, #A78BFA); border-radius: 50%; color: #fff; font-size: 13px; font-weight: 700; }
.a-nick { font-size: 13px; font-weight: 600; color: #fff; }
.a-role { font-size: 11px; color: #A78BFA; }
.logout { width: 100%; padding: 8px; border-radius: 8px; cursor: pointer; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.06); color: #8b8d98; font-size: 12px; }
.logout:hover { color: #ef4444; border-color: rgba(239,68,68,0.3); }
</style>
