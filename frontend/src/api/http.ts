import axios, { type AxiosError } from "axios";
import { ElMessage } from "element-plus";

export interface ApiResponse<T = unknown> {
  code: number;
  message: string;
  data: T;
}

const http: any = axios.create({
  baseURL: "/api/v1",
  timeout: 15_000,
});

http.interceptors.request.use((config: any) => {
  const token = localStorage.getItem("julang_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

http.interceptors.response.use(
  (res: any) => {
    const payload = res.data as ApiResponse;
    if (payload.code && payload.code !== 0) {
      ElMessage.error(payload.message || "请求失败");
      return Promise.reject(new Error(payload.message));
    }
    return payload.data;
  },
  (err: AxiosError) => {
    const d = (err.response?.data as any) || {};
    let msg: string;
    if (typeof d.detail === "string") {
      msg = d.detail;
    } else if (typeof d.detail === "object" && d.detail?.message) {
      msg = d.detail.message;
    } else {
      msg = d.message || err.message || "网络错误";
    }
    ElMessage.error(msg);
    return Promise.reject(err);
  }
);

export default http;
