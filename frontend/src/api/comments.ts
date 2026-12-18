import http from "./http";

function call<T>(p: Promise<any>): Promise<T> { return p as Promise<T>; }

export interface CommentOut {
  id: number; drama_id: number; user_id: number; user_nickname: string;
  parent_id: number | null; content: string; likes_count: number;
  moderation_status?: string; created_at: string;
}

export const commentsApi = {
  list(dramaId: number, limit = 100) {
    return call<CommentOut[]>(http.get(`/comments`, { params: { drama_id: dramaId, limit } }));
  },
  create(body: { drama_id: number; content: string; parent_id?: number | null }) {
    return call<CommentOut>(http.post(`/comments`, body));
  },
  like(id: number) { return call<{ likes_count: number }>(http.post(`/comments/${id}/like`)); },
  remove(id: number) { return call<void>(http.delete(`/comments/${id}`)); },
};
