import http from "./http";

function call<T>(p: Promise<any>): Promise<T> { return p as Promise<T>; }

export interface ProfileMe {
  id: number; nickname: string; phone: string; avatar: string | null;
  status: string; banned_until: string | null; ban_reason: string | null;
  warn_count: number; created_at: string;
  stats: { comments: number; watching: number };
}

export interface WatchingItem {
  drama_id: number; drama_title: string; drama_cover: string | null;
  drama_category: string | null; episodes_count: number;
  episode_id: number; episode_number: number; episode_title: string | null;
  position_seconds: number; watched_at: string;
}

export const profileApi = {
  me() { return call<ProfileMe>(http.get("/profile/me")); },
  myComments() { return call<any[]>(http.get("/profile/my-comments")); },
  watching() { return call<WatchingItem[]>(http.get("/profile/watching")); },
  upsertWatching(body: { drama_id: number; episode_id: number; episode_number: number; position_seconds?: number }) {
    return call<void>(http.post("/profile/watching", body));
  },
  removeWatching(dramaId: number) {
    return call<void>(http.delete(`/profile/watching/${dramaId}`));
  },
};

export const searchApi = {
  search(q: string, limit = 20) {
    return call<{ total: number; items: any[] }>(http.get("/home/search", { params: { q, limit } }));
  },
};
