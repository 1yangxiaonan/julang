import http from "./http";

function call<T>(p: Promise<any>): Promise<T> { return p as Promise<T>; }

export interface AdminStats {
  users_total: number; users_banned: number;
  dramas_total: number; dramas_published: number;
  episodes_total: number;
  comments_total: number; comment_pending: number; comment_approved: number; comment_rejected: number;
  warn_records_24h: number;
}

export interface AdminActionLog {
  id: number; admin_id: number; admin_nickname: string | null;
  action: string; target_type: string | null; target_id: number | null;
  target_ids: number[] | null; detail: string | null;
  ip_address: string | null; created_at: string;
}

export const adminApi = {
  stats() { return call<AdminStats>(http.get("/admin/stats")); },
  // Dramas
  dramas(status?: string) { return call<any[]>(http.get("/admin/dramas", { params: { status } })); },
  createDrama(body: any) { return call<any>(http.post("/admin/dramas", body)); },
  updateDrama(id: number, body: any) { return call<any>(http.put(`/admin/dramas/${id}`, body)); },
  deleteDrama(id: number) { return call<any>(http.delete(`/admin/dramas/${id}`)); },
  publishDrama(id: number) { return call<any>(http.post(`/admin/dramas/${id}/publish`)); },
  offlineDrama(id: number) { return call<any>(http.post(`/admin/dramas/${id}/offline`)); },
  batchPublish(ids: number[]) { return call<any>(http.post("/admin/dramas/batch-publish", { ids })); },
  batchOffline(ids: number[]) { return call<any>(http.post("/admin/dramas/batch-offline", { ids })); },
  batchDeleteDramas(ids: number[]) { return call<any>(http.delete("/admin/dramas/batch", { data: { ids } })); },
  // Users
  users(status?: string) { return call<any[]>(http.get("/admin/users", { params: { status } })); },
  banUser(id: number) { return call<any>(http.post(`/admin/users/${id}/ban`)); },
  unbanUser(id: number) { return call<any>(http.post(`/admin/users/${id}/unban`)); },
  batchBanUsers(ids: number[]) { return call<any>(http.post("/admin/users/batch-ban", { ids })); },
  batchUnbanUsers(ids: number[]) { return call<any>(http.post("/admin/users/batch-unban", { ids })); },
  // Comments
  comments(params: { status?: string; keyword?: string; limit?: number; offset?: number } = {}) {
    return call<{ total: number; items: any[] }>(http.get("/admin/comments", { params }));
  },
  approveComment(id: number) { return call<any>(http.post(`/admin/comments/${id}/approve`)); },
  rejectComment(id: number) { return call<any>(http.post(`/admin/comments/${id}/reject`)); },
  deleteComment(id: number) { return call<any>(http.delete(`/admin/comments/${id}`)); },
  hideComment(id: number) { return call<any>(http.post(`/admin/comments/${id}/hide`)); },
  batchApproveComments(ids: number[]) { return call<any>(http.post("/admin/comments/batch-approve", { ids })); },
  batchRejectComments(ids: number[]) { return call<any>(http.post("/admin/comments/batch-reject", { ids })); },
  batchDeleteComments(ids: number[]) { return call<any>(http.delete("/admin/comments/batch", { data: { ids } })); },
  // Sensitive Words
  sensitiveWords(level?: number) { return call<any[]>(http.get("/admin/sensitive-words", { params: { level } })); },
  createSensitiveWord(body: any) { return call<any>(http.post("/admin/sensitive-words", body)); },
  updateSensitiveWord(id: number, body: any) { return call<any>(http.put(`/admin/sensitive-words/${id}`, body)); },
  deleteSensitiveWord(id: number) { return call<any>(http.delete(`/admin/sensitive-words/${id}`)); },
  toggleSensitiveWord(id: number) { return call<any>(http.post(`/admin/sensitive-words/${id}/toggle`)); },
  batchEnableSw(ids: number[]) { return call<any>(http.post("/admin/sensitive-words/batch-enable", { ids })); },
  batchDisableSw(ids: number[]) { return call<any>(http.post("/admin/sensitive-words/batch-disable", { ids })); },
  batchDeleteSw(ids: number[]) { return call<any>(http.delete("/admin/sensitive-words/batch", { data: { ids } })); },
  // Action Logs
  actionLogs(params: { page?: number; size?: number; keyword?: string; admin_id?: number; action?: string; target_type?: string } = {}) {
    return call<{ total: number; items: AdminActionLog[] }>(http.get("/admin/action-logs", { params }));
  },
};
