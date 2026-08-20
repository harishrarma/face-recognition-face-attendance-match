import axios from "axios";

const api = axios.create({ baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1" });
api.interceptors.request.use((config) => { if (typeof window !== "undefined") { const token = localStorage.getItem("token"); if (token) config.headers.Authorization = `Bearer ${token}`; } return config; });
export const authService = { login: (email: string, password: string) => { const form = new URLSearchParams(); form.set("username", email); form.set("password", password); return api.post("/auth/login", form, { headers: { "Content-Type": "application/x-www-form-urlencoded" } }); }, me: () => api.get("/users/me") };
export const dashboardService = { summary: () => api.get("/reports/summary") };
export const employeeService = { list: () => api.get("/employees"), create: (data: any) => api.post("/employees", data), update: (id: number, data: any) => api.put(`/employees/${id}`, data), remove: (id: number) => api.delete(`/employees/${id}`) };
export const attendanceService = { list: () => api.get("/attendance") };
export const recognitionService = { enroll: (data: any) => api.post("/recognition/enroll", data), recognize: (data: any) => api.post("/recognition/recognize", data) };
export default api;
