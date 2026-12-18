<script setup lang="ts">
import { RouterLink, RouterView, useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import { ElMessage, ElMessageBox } from "element-plus";
import { computed, ref, onMounted, onUnmounted } from "vue";

const router = useRouter();
const auth = useAuthStore();
const scrolled = ref(false);

const navItems = [
  { to: "/", label: "首页" },
  { to: "/dramas", label: "剧集" },
  { to: "/favorites", label: "我的收藏" },
];

function onScroll() {
  scrolled.value = window.scrollY > 20;
}
onMounted(() => window.addEventListener("scroll", onScroll));
onUnmounted(() => window.removeEventListener("scroll", onScroll));

async function onLogout() {
  await ElMessageBox.confirm("确定退出登录？", "提示", { type: "warning" });
  auth.logout();
  ElMessage.success("已退出");
  router.push("/");
}

const avatarLetter = computed(() => auth.user?.nickname?.charAt(0).toUpperCase() || "?");
</script>

<template>
  <div class="app-wrap">
    <header class="topbar" :class="{ scrolled }">
      <div class="topbar-inner">
        <RouterLink to="/" class="logo">
          <div class="logo-mark">
            <span class="logo-char">剧</span>
            <span class="logo-ring"></span>
          </div>
          <span class="logo-text">剧浪 <em>Julang</em></span>
        </RouterLink>

        <nav class="nav">
          <RouterLink
            v-for="n in navItems"
            :key="n.to"
            :to="n.to"
            class="nav-item"
            active-class="active"
          >{{ n.label }}<span class="nav-underline"></span></RouterLink>
        </nav>

        <div class="top-search" @click="router.push({ path: '/search' })">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <span>搜索剧集…</span>
        </div>

        <div class="actions">
          <template v-if="auth.isAdmin">
            <RouterLink to="/admin" class="btn-admin">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/></svg>
              管理后台
            </RouterLink>
          </template>
          <template v-if="auth.isLoggedIn">
            <RouterLink to="/profile" class="user-chip">
              <span class="avatar">{{ avatarLetter }}</span>
              <span class="nick">{{ auth.user?.nickname }}</span>
            </RouterLink>
            <button class="btn-logout" @click="onLogout">退出</button>
          </template>
          <template v-else>
            <RouterLink to="/login" class="btn-outline">登录</RouterLink>
            <RouterLink to="/register" class="btn-primary">免费注册</RouterLink>
          </template>
        </div>
      </div>
    </header>

    <main class="main">
      <RouterView v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </RouterView>
    </main>

    <footer class="footer">
      <div class="footer-inner">
        <div class="footer-brand">剧浪 Julang · 短剧观看平台</div>
        <div class="footer-links">
          <a>关于我们</a>
          <a>版权声明</a>
          <a>用户协议</a>
          <a>联系客服</a>
        </div>
        <div class="footer-copy">© {{ new Date().getFullYear() }} Julang. All rights reserved.</div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.app-wrap { min-height: 100vh; display: flex; flex-direction: column; }
.main { flex: 1; padding-bottom: 0; }

/* ===== 顶部导航 ===== */
.topbar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 100;
  height: 64px; transition: all 0.35s cubic-bezier(.2,.9,.3,1);
  background: transparent;
}
.topbar.scrolled {
  background: rgba(7, 8, 13, 0.85);
  backdrop-filter: blur(20px) saturate(1.5);
  border-bottom: 1px solid var(--border);
  box-shadow: 0 4px 32px rgba(0, 0, 0, 0.3);
}
.topbar-inner {
  max-width: 1680px; margin: 0 auto; padding: 0 28px; height: 100%;
  display: flex; align-items: center; gap: 36px;
}

/* Logo */
.logo { display: flex; align-items: center; gap: 10px; }
.logo-mark {
  position: relative;
  width: 36px; height: 36px; display: grid; place-items: center;
  background: var(--primary-grad);
  border-radius: 10px;
  box-shadow: 0 4px 20px var(--primary-glow);
}
.logo-char { color: #fff; font-weight: 800; font-size: 18px; }
.logo-ring {
  position: absolute; inset: -3px; border-radius: 12px;
  border: 1px solid rgba(251, 114, 153, 0.3);
  animation: pulse-glow 3s ease-in-out infinite;
}
.logo-text {
  font-size: 17px; font-weight: 800; color: #fff; letter-spacing: -0.5px;
}
.logo-text em {
  font-style: normal; font-weight: 500; font-size: 12px;
  color: var(--text-muted); letter-spacing: 1px; margin-left: 2px;
}

/* Nav */
.nav { display: flex; gap: 4px; }
.nav-item {
  position: relative;
  padding: 8px 16px; font-size: 14px; font-weight: 500;
  color: var(--text-dim); transition: color 0.2s;
}
.nav-underline {
  position: absolute; left: 50%; bottom: 2px;
  width: 0; height: 2px; border-radius: 2px;
  background: var(--primary-grad);
  transition: all 0.3s cubic-bezier(.2,.9,.3,1);
  transform: translateX(-50%);
}
.nav-item:hover { color: #fff; }
.nav-item:hover .nav-underline { width: 60%; }
.nav-item.active { color: #fff; }
.nav-item.active .nav-underline { width: 70%; }

/* Actions */
.actions { margin-left: auto; display: flex; align-items: center; gap: 10px; }

/* Top search */
.top-search {
  display: flex; align-items: center; gap: 8px;
  padding: 7px 16px; border-radius: 10px; cursor: pointer;
  background: rgba(255,255,255,0.04); border: 1px solid var(--border);
  color: var(--text-muted); font-size: 13px;
  transition: all 0.2s;
}
.top-search:hover { background: rgba(255,255,255,0.07); border-color: var(--border-strong); color: var(--text-dim); }
.top-search span { white-space: nowrap; }

.btn-logout {
  padding: 6px 12px; border-radius: 8px; cursor: pointer;
  background: none; border: 1px solid var(--border);
  color: var(--text-muted); font-size: 12px;
  transition: all 0.2s;
}
.btn-logout:hover { border-color: rgba(239,68,68,0.4); color: #ef4444; }
.btn-primary {
  padding: 8px 20px; border-radius: 10px;
  background: var(--primary-grad);
  color: #fff; font-weight: 600; font-size: 13px;
  box-shadow: 0 4px 16px var(--primary-glow);
  transition: all 0.2s;
}
.btn-primary:hover { transform: translateY(-1px); box-shadow: 0 6px 24px var(--primary-glow); filter: brightness(1.08); }
.btn-outline {
  padding: 8px 20px; border-radius: 10px;
  border: 1px solid var(--border-strong);
  color: var(--text-dim); font-size: 13px; font-weight: 500;
  transition: all 0.2s;
}
.btn-outline:hover { border-color: rgba(255, 255, 255, 0.3); color: #fff; background: rgba(255,255,255,0.04); }

.btn-admin {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 6px 14px; border-radius: 10px;
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.25);
  color: #a5b4fc; font-size: 12px; font-weight: 600;
  transition: all 0.2s;
}
.btn-admin:hover { background: rgba(99, 102, 241, 0.18); color: #c7d2fe; }

.user-chip {
  display: flex; align-items: center; gap: 8px;
  padding: 5px 6px 5px 14px; border-radius: 100px; cursor: pointer;
  background: rgba(255,255,255,0.04);
  border: 1px solid var(--border);
  transition: all 0.2s;
}
.user-chip:hover { background: rgba(255,255,255,0.08); border-color: var(--border-strong); }
.avatar {
  width: 28px; height: 28px; display: grid; place-items: center;
  background: var(--primary-grad);
  border-radius: 50%; color: #fff; font-size: 13px; font-weight: 700;
}
.nick { font-size: 13px; color: #fff; font-weight: 500; }

/* Footer */
.footer {
  background: var(--bg-elev);
  border-top: 1px solid var(--border);
  padding: 40px 0 28px; margin-top: 60px;
}
.footer-inner {
  max-width: 1680px; margin: 0 auto; padding: 0 28px;
  display: grid; grid-template-columns: 1fr auto 1fr; gap: 20px;
  align-items: center; font-size: 13px; color: var(--text-muted);
}
.footer-brand { font-weight: 600; color: var(--text-dim); }
.footer-links { display: flex; gap: 22px; }
.footer-links a { cursor: pointer; transition: color 0.2s; }
.footer-links a:hover { color: var(--primary); }
.footer-copy { text-align: right; font-size: 12px; }

/* Transition */
.fade-enter-active, .fade-leave-active { transition: opacity 0.25s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

@media (max-width: 768px) {
  .nav { display: none; }
  .topbar-inner { padding: 0 20px; gap: 12px; }
  .footer-inner { grid-template-columns: 1fr; text-align: center; gap: 12px; }
  .footer-copy { text-align: center; }
}
</style>
