const API_ROOT = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5000/api/v1";

const storage = {
  get accessToken() {
    if (typeof window === "undefined") return "";
    return localStorage.getItem("im_access_token") || "";
  },
  get refreshToken() {
    if (typeof window === "undefined") return "";
    return localStorage.getItem("im_refresh_token") || "";
  },
  setTokens(accessToken, refreshToken) {
    if (typeof window === "undefined") return;
    localStorage.setItem("im_access_token", accessToken);
    localStorage.setItem("im_refresh_token", refreshToken);
  },
  clear() {
    if (typeof window === "undefined") return;
    localStorage.removeItem("im_access_token");
    localStorage.removeItem("im_refresh_token");
  },
};

async function refreshAccessToken() {
  const refreshToken = storage.refreshToken;
  if (!refreshToken) return null;

  const response = await fetch(`${API_ROOT}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refreshToken }),
  });

  if (!response.ok) {
    storage.clear();
    return null;
  }

  const body = await response.json();
  const data = body.data || {};
  storage.setTokens(data.accessToken, data.refreshToken);
  return data.accessToken;
}

export async function apiRequest(path, options = {}, retry = true) {
  const headers = {
    ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
    ...(options.headers || {}),
  };

  const accessToken = storage.accessToken;
  if (accessToken) headers.Authorization = "Bearer " + accessToken;

  const response = await fetch(`${API_ROOT}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401 && retry) {
    const newToken = await refreshAccessToken();
    if (newToken) {
      return apiRequest(path, options, false);
    }
  }

  const rawText = await response.text().catch(() => "");
  let body = {};
  try {
    body = rawText ? JSON.parse(rawText) : {};
  } catch {
    body = { message: rawText || "Invalid response format" };
  }
  if (!response.ok) {
    throw new Error(body.message || "Request failed");
  }

  return body.data;
}

export const authApi = {
  register: (payload) => apiRequest("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) => apiRequest("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  logout: (payload) => apiRequest("/auth/logout", { method: "POST", body: JSON.stringify(payload) }),
};

export const userApi = {
  profile: () => apiRequest("/users/profile"),
  updateProfile: (payload) => apiRequest("/users/profile", { method: "PUT", body: JSON.stringify(payload) }),
  analytics: () => apiRequest("/users/analytics"),
};

export const interviewApi = {
  create: (payload) => apiRequest("/interviews", { method: "POST", body: JSON.stringify(payload) }),
  createWithResume: (formData) => apiRequest("/interviews", { method: "POST", body: formData }),
  list: (query = "") => apiRequest(`/interviews${query ? `?${query}` : ""}`),
  getById: (id) => apiRequest(`/interviews/${id}`),
  update: (id, payload) => apiRequest(`/interviews/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  remove: (id) => apiRequest(`/interviews/${id}`, { method: "DELETE" }),
};

export const feedbackApi = {
  generate: (interviewId) => apiRequest(`/feedback/generate/${interviewId}`, { method: "POST" }),
  get: (interviewId) => apiRequest(`/feedback/${interviewId}`),
};

export { storage };
