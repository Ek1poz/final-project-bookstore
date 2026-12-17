import axios from "axios";

const api = axios.create({ baseURL: "/api" });

// Add the JWT token to every request.
api.interceptors.request.use((config) => {
  const access = localStorage.getItem("access_token");
  if (access) {
    config.headers.Authorization = `Bearer ${access}`;
  }
  return config;
});

// If the token has expired (401), get a new one and repeat the request once.
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const refresh = localStorage.getItem("refresh_token");
    if (error.response?.status !== 401 || !refresh || error.config.retried) {
      return Promise.reject(error);
    }

    try {
      const response = await axios.post("/api/auth/token/refresh/", { refresh });
      localStorage.setItem("access_token", response.data.access);
    } catch {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      return Promise.reject(error);
    }

    error.config.retried = true;
    return api(error.config);
  },
);

// Text for the user: the backend puts the reason into "detail".
export function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error) && error.response?.data?.detail) {
    return error.response.data.detail;
  }
  return "Something went wrong. Please try again.";
}

export default api;
