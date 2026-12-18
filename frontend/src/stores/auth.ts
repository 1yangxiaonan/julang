import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { authApi, type UserOut } from "@/api/auth";

export const useAuthStore = defineStore("auth", () => {
  const token = ref<string | null>(localStorage.getItem("julang_token"));
  const user = ref<UserOut | null>(null);

  const isLoggedIn = computed(() => !!token.value);
  const isAdmin = computed(() => user.value?.role === "admin");

  function setToken(t: string) {
    token.value = t;
    localStorage.setItem("julang_token", t);
  }
  function logout() {
    token.value = null;
    user.value = null;
    localStorage.removeItem("julang_token");
  }
  async function bootstrap() {
    if (!token.value) return;
    try { user.value = await authApi.me(); } catch { logout(); }
  }

  return { token, user, isLoggedIn, isAdmin, setToken, logout, bootstrap };
});
