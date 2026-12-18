import http from "./http";

function call<T>(p: Promise<any>): Promise<T> { return p as Promise<T>; }

export const favoritesApi = {
  list() { return call<any[]>(http.get("/favorites")); },
  add(dramaId: number) { return call<void>(http.post(`/favorites/${dramaId}`)); },
  remove(dramaId: number) { return call<void>(http.delete(`/favorites/${dramaId}`)); },
};

export const homeApi = {
  get() { return call<any>(http.get("/home")); },
};
