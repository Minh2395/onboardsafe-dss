import axios from "axios";
export const BASE =
  import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";
export const token = () => sessionStorage.getItem("token");
export const api = axios.create({ baseURL: BASE });
api.interceptors.request.use((c) => {
  if (token()) c.headers.Authorization = `Bearer ${token()}`;
  return c;
});
api.interceptors.response.use(undefined, (e) => {
  if (e.response?.status === 401 && !e.config.url.includes("/login")) {
    sessionStorage.removeItem("token");
    location.assign("/login");
  }
  return Promise.reject(e);
});
export type Case = {
  id: number;
  title: string;
  score: number;
  status: string;
  evidence?: object;
  notes?: { id: number; decision: string; reason: string }[];
};
