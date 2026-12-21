import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const routes = [
  { path: "/", component: () => import("@/views/Home.vue") },
  { path: "/login", component: () => import("@/views/Login.vue") },
  { path: "/register", component: () => import("@/views/Register.vue") },
  { path: "/dramas", component: () => import("@/views/Dramas.vue") },
  { path: "/dramas/:id", component: () => import("@/views/DramaDetail.vue") },
  { path: "/dramas/:id/ep/:epId", component: () => import("@/views/Player.vue") },
  { path: "/favorites", component: () => import("@/views/Favorites.vue") },
  { path: "/search", component: () => import("@/views/Search.vue") },
  { path: "/profile", component: () => import("@/views/UserCenter.vue") },
  { path: "/user/:id", component: () => import("@/views/UserProfile.vue") },
  {
    path: "/admin", component: () => import("@/views/admin/AdminLayout.vue"),
    meta: { requiresAdmin: true },
    children: [
      { path: "", redirect: "/admin/dashboard" },
      { path: "dashboard", component: () => import("@/views/admin/Dashboard.vue") },
      { path: "dramas", component: () => import("@/views/admin/Dramas.vue") },
      { path: "users", component: () => import("@/views/admin/Users.vue") },
      { path: "comments", component: () => import("@/views/admin/Comments.vue") },
      { path: "sensitive-words", component: () => import("@/views/admin/SensitiveWords.vue") },
      { path: "action-logs", component: () => import("@/views/admin/ActionLogs.vue") },
    ],
  },
];

const router = createRouter({ history: createWebHistory(), routes });

router.beforeEach(async (to: any, _from: any, next: any) => {
  const auth = useAuthStore();
  if (to.meta.requiresAdmin) {
    if (!auth.isLoggedIn) return next("/login");
    if (!auth.user) {
      await auth.bootstrap();
    }
    if (!auth.isAdmin) return next("/");
  }
  next();
});

export default router;
