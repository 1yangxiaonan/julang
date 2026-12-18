import http from "./http";

function call<T>(p: Promise<any>): Promise<T> { return p as Promise<T>; }

export interface UserOut {
  id: number; nickname: string; phone: string; email: string;
  avatar: string | null; role: string; status: string;
  warn_count?: number; banned_until?: string | null;
}

export const authApi = {
  login(body: { account: string; password: string }) {
    return call<{ access_token: string }>(http.post("/auth/login", body));
  },
  register(body: { nickname: string; email: string; phone: string; password: string }) {
    return call<void>(http.post("/auth/register", body));
  },
  me() { return call<UserOut>(http.get("/auth/me")); },
};
