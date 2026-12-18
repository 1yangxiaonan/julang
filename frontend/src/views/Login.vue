<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useRouter, RouterLink, useRoute } from "vue-router";
import { ElMessage } from "element-plus";
import { authApi } from "@/api/auth";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const route = useRoute();
const auth = useAuthStore();

const form = ref({ account: "", password: "", showPassword: false });
const loading = ref(false);
const mounted = ref(false);
onMounted(() => { mounted.value = true; });

async function doLogin() {
  if (!form.value.account || !form.value.password) { ElMessage.warning("请输入账号和密码"); return; }
  loading.value = true;
  try {
    const token = await authApi.login({ account: form.value.account, password: form.value.password });
    auth.setToken(token.access_token);
    await auth.bootstrap();
    ElMessage.success(`欢迎回来，${auth.user?.nickname ?? "用户"}`);
    const redirect = route.query.redirect as string;
    router.push(redirect || "/");
  } catch { /* http 拦截器已弹 toast */ }
  loading.value = false;
}
</script>

<template>
  <div class="auth-page">
    <!-- 精简顶部导航 -->
    <header class="auth-topbar">
      <RouterLink to="/" class="auth-logo">
        <span class="brand-mark"><span class="brand-inner">剧</span><span class="brand-glow"></span></span>
        <span class="brand-title">剧浪 Julang</span>
      </RouterLink>
      <RouterLink to="/" class="auth-back">← 返回首页</RouterLink>
    </header>

    <div class="bg-blobs">
      <div class="blob b1"></div>
      <div class="blob b2"></div>
      <div class="blob b3"></div>
    </div>

    <div class="auth-card" :class="{ show: mounted }">
      <RouterLink to="/" class="auth-brand">
        <span class="brand-mark"><span class="brand-inner">剧</span><span class="brand-glow"></span></span>
        <div class="brand-text"><div class="brand-title">剧浪 Julang</div><div class="brand-sub">每一刻都入戏</div></div>
      </RouterLink>

      <h1 class="auth-title">欢迎回来 👋</h1>
      <p class="auth-subtitle">登录继续你的追剧之旅</p>

      <form class="auth-form" @submit.prevent="doLogin">
        <label class="field">
          <span class="field-icon">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
          </span>
          <input v-model="form.account" type="text" placeholder="邮箱或手机号" autocomplete="username" required />
        </label>

        <label class="field">
          <span class="field-icon">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
          </span>
          <input
            v-model="form.password"
            :type="form.showPassword ? 'text' : 'password'"
            placeholder="请输入密码"
            autocomplete="current-password"
            minlength="6" required
          />
          <button type="button" class="toggle-pwd" @click="form.showPassword = !form.showPassword">
            <svg v-if="!form.showPassword" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>
            <svg v-else width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/><line x1="2" x2="22" y1="2" y2="22"/></svg>
          </button>
        </label>

        <button type="submit" class="auth-btn primary" :disabled="loading">
          <span v-if="!loading" class="btn-label">
            登 录
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
          </span>
          <span v-else class="btn-loading">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="spin"><path d="M21 12a9 9 0 1 1-6.219-8.56"/></svg>
            登录中...
          </span>
        </button>
      </form>

      <div class="auth-footer">
        还没有账号？<RouterLink to="/register" class="link">立即注册 →</RouterLink>
      </div>
    </div>

    <div class="auth-hero">
      <div class="hero-glow"></div>
      <div class="hero-content">
        <div class="hero-tagline"><span class="dot"></span>剧浪 · 短剧观看平台</div>
        <h2 class="hero-title">每一集<br />都值得被认真看完</h2>
        <p class="hero-desc">全网短剧一手掌握，高清流畅随时看。登录解锁：</p>
        <ul class="hero-features">
          <li><span class="feat-icon">📺</span><span>高清无广告 · 全网短剧资源</span></li>
          <li><span class="feat-icon">📑</span><span>追剧进度云同步 · 多端继续</span></li>
          <li><span class="feat-icon">⭐</span><span>个性化推荐 · 越用越懂你</span></li>
        </ul>
        <div class="hero-stats">
          <div class="stat"><div class="stat-num">1000+</div><div class="stat-lbl">精品短剧</div></div>
          <div class="stat"><div class="stat-num">108P</div><div class="stat-lbl">高清画质</div></div>
          <div class="stat"><div class="stat-num">∞</div><div class="stat-lbl">免费观看</div></div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-page { min-height: 100vh; display: grid; grid-template-columns: 460px 1fr; background: #07080d; position: relative; overflow: hidden; padding-top: 64px; }

/* 精简顶部导航 */
.auth-topbar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 100;
  height: 64px; display: flex; align-items: center; justify-content: space-between;
  padding: 0 36px;
  background: rgba(7, 8, 13, 0.85); backdrop-filter: blur(20px) saturate(1.5);
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
.auth-logo { display: flex; align-items: center; gap: 10px; text-decoration: none; }
.auth-logo .brand-mark { width: 32px; height: 32px; border-radius: 8px; }
.auth-logo .brand-inner { font-size: 15px; }
.auth-logo .brand-title { font-size: 16px; font-weight: 800; color: #fff; }
.auth-back {
  font-size: 13px; color: #989aa8; text-decoration: none; font-weight: 500;
  padding: 8px 16px; border-radius: 10px;
  background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08);
  transition: all 0.2s;
}
.auth-back:hover { color: #fff; background: rgba(255,255,255,0.08); border-color: rgba(255,255,255,0.2); }

.bg-blobs { position: absolute; top: 64px; left: 0; right: 0; bottom: 0; pointer-events: none; z-index: 0; }
.blob { position: absolute; border-radius: 50%; filter: blur(100px); opacity: 0.15; animation: float 20s ease-in-out infinite; }
.b1 { width: 400px; height: 400px; background: #FB7299; top: -100px; left: -100px; }
.b2 { width: 300px; height: 300px; background: #6366f1; bottom: -80px; left: 20%; animation-delay: -7s; }
.b3 { width: 250px; height: 250px; background: #A78BFA; top: 40%; right: 30%; animation-delay: -14s; }
@keyframes float { 0%,100%{transform:translate(0,0) scale(1)} 33%{transform:translate(30px,-40px) scale(1.1)} 66%{transform:translate(-20px,20px) scale(0.95)} }

.auth-card { position: relative; z-index: 1; display: flex; flex-direction: column; justify-content: center; padding: 60px 52px; gap: 22px; background: rgba(14,15,20,0.95); backdrop-filter: blur(20px); transform: translateX(-30px); opacity: 0; transition: transform 0.8s cubic-bezier(.2,.9,.3,1.2), opacity 0.6s; }
.auth-card.show { transform: translateX(0); opacity: 1; }

.auth-brand { display: flex; align-items: center; gap: 12px; text-decoration: none; }
.brand-mark { width: 44px; height: 44px; display: grid; place-items: center; background: linear-gradient(135deg, #FB7299, #A78BFA); border-radius: 12px; position: relative; box-shadow: 0 4px 20px rgba(251,114,153,0.4); }
.brand-mark:hover { transform: rotate(-5deg) scale(1.05); transition: transform 0.2s; }
.brand-inner { color: #fff; font-weight: 800; font-size: 20px; }
.brand-glow { position: absolute; inset: -4px; border-radius: 14px; background: linear-gradient(135deg, #FB7299, #A78BFA); opacity: 0.3; filter: blur(12px); z-index: -1; }
.brand-title { font-size: 20px; font-weight: 800; color: #fff; }
.brand-sub { font-size: 11px; color: #6b6f7a; letter-spacing: 2px; text-transform: uppercase; }

.auth-title { font-size: 28px; font-weight: 800; color: #fff; margin: 12px 0 -6px; letter-spacing: -0.5px; }
.auth-subtitle { color: #6b6f7a; font-size: 14px; margin: 0 0 8px; }
.auth-form { display: flex; flex-direction: column; gap: 14px; }

.field { position: relative; display: flex; align-items: center; }
.field-icon { position: absolute; left: 14px; color: #555; display: flex; align-items: center; pointer-events: none; transition: color 0.15s; }
.field input { width: 100%; background: #15161c; border: 1px solid rgba(255,255,255,0.06); border-radius: 12px; padding: 13px 44px 13px 42px; color: #e4e4e7; font-size: 14px; outline: none; transition: all 0.2s; box-sizing: border-box; }
.field input::placeholder { color: #3f4048; }
.field input:focus { border-color: rgba(167,139,250,0.5); background: #1a1b23; box-shadow: 0 0 0 4px rgba(167,139,250,0.1); }
.field input:focus + .field-icon, .field:focus-within .field-icon { color: #A78BFA; }
.toggle-pwd { position: absolute; right: 12px; background: none; border: none; cursor: pointer; color: #3f4048; padding: 4px; display: flex; transition: color 0.15s; }
.toggle-pwd:hover { color: #8b8d98; }

.auth-btn { padding: 14px; border-radius: 12px; font-size: 15px; font-weight: 700; cursor: pointer; border: none; transition: all 0.25s; position: relative; overflow: hidden; margin-top: 6px; }
.auth-btn.primary { background: linear-gradient(135deg, #FB7299, #A78BFA); color: #fff; box-shadow: 0 4px 20px rgba(251,114,153,0.35); }
.auth-btn.primary:hover:not(:disabled) { transform: translateY(-2px); box-shadow: 0 8px 28px rgba(251,114,153,0.5); filter: brightness(1.05); }
.auth-btn.primary:active:not(:disabled) { transform: translateY(0); }
.auth-btn:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }
.btn-label { display: flex; align-items: center; justify-content: center; gap: 8px; }
.btn-loading { display: flex; align-items: center; justify-content: center; gap: 10px; }
.spin { animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.auth-footer { text-align: center; font-size: 13px; color: #6b6f7a; margin-top: 4px; }
.link { color: #A78BFA; text-decoration: none; font-weight: 600; transition: 0.15s; }
.link:hover { color: #ffb572; }

.auth-hero { position: relative; background: linear-gradient(160deg, #1a1110 0%, #07080d 60%); display: flex; align-items: center; padding: 80px; overflow: hidden; }
.hero-glow { position: absolute; width: 600px; height: 600px; background: radial-gradient(circle, rgba(251,114,153,0.15), transparent 70%); top: -100px; right: -100px; animation: hero-pulse 6s ease-in-out infinite; }
@keyframes hero-pulse { 0%,100%{opacity:.6;transform:scale(1)} 50%{opacity:1;transform:scale(1.05)} }
.hero-content { position: relative; z-index: 2; max-width: 520px; color: #fff; animation: hero-in 1s ease 0.2s both; }
@keyframes hero-in { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }

.hero-tagline { display: inline-flex; align-items: center; gap: 8px; font-size: 12px; letter-spacing: 3px; color: #A78BFA; font-weight: 600; padding: 6px 14px; background: rgba(167,139,250,0.1); border: 1px solid rgba(167,139,250,0.2); border-radius: 100px; margin-bottom: 24px; }
.dot { width: 6px; height: 6px; background: #A78BFA; border-radius: 50%; animation: blink 2s infinite; }
@keyframes blink { 50% { opacity: 0.3; } }
.hero-title { font-size: 42px; font-weight: 800; line-height: 1.25; letter-spacing: -1px; margin: 0 0 16px; background: linear-gradient(135deg, #fff 30%, #ffb572 100%); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.hero-desc { color: #8b8d98; font-size: 15px; line-height: 1.8; margin: 0 0 28px; }
.hero-features { list-style: none; padding: 0; margin: 0 0 36px; display: flex; flex-direction: column; gap: 12px; }
.hero-features li { display: flex; align-items: center; gap: 12px; font-size: 14px; color: #c4c7cc; }
.feat-icon { width: 34px; height: 34px; display: grid; place-items: center; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.06); border-radius: 10px; font-size: 16px; }
.hero-stats { display: flex; gap: 24px; padding-top: 24px; border-top: 1px solid rgba(255,255,255,0.06); }
.stat .stat-num { font-size: 24px; font-weight: 800; background: linear-gradient(135deg, #FB7299, #A78BFA); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.stat .stat-lbl { font-size: 12px; color: #6b6f7a; margin-top: 2px; }

@media (max-width: 900px) {
  .auth-page { grid-template-columns: 1fr; }
  .auth-hero { display: none; }
  .auth-card { padding: 40px 24px; max-width: none; }
  .blob { display: none; }
}
</style>
