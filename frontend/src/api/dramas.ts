import http from "./http";

function call<T>(p: Promise<any>): Promise<T> { return p as Promise<T>; }

export interface DramaCard {
  id: number; title: string; cover_url: string | null;
  description?: string | null; category?: string | null;
  tags?: string[] | null; episodes_count: number; hot_score: number;
}

export interface EpisodeItem { id: number; number: number; title: string | null; video_url: string; }

export interface DramaDetail extends DramaCard { episodes: EpisodeItem[]; }

export const dramasApi = {
  list(params: { category?: string; keyword?: string; limit?: number; offset?: number } = {}) {
    return call<DramaCard[]>(http.get("/dramas", { params }));
  },
  detail(id: number) { return call<DramaDetail>(http.get(`/dramas/${id}`)); },
  similar(id: number, limit = 6) { return call<any[]>(http.get(`/dramas/${id}/similar`, { params: { limit } })); },
};
