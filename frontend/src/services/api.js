import axios from "axios";

const rawEnvBaseUrl = (import.meta.env.VITE_API_BASE_URL || "").trim().replace(/\/+$/, "");
const devFallbackBaseUrl = import.meta.env.DEV ? "http://localhost:8000" : "";
const resolvedOrigin = (rawEnvBaseUrl || devFallbackBaseUrl).replace(/\/api\/v1$/i, "");

if (!resolvedOrigin && import.meta.env.PROD) {
  console.error(
    "VITE_API_BASE_URL is not configured for production build. " +
      "Set VITE_API_BASE_URL=https://your-render-backend-url in Vercel environment variables."
  );
}

export const BACKEND_ORIGIN = resolvedOrigin;
export const API_BASE_URL = BACKEND_ORIGIN ? `${BACKEND_ORIGIN}/api/v1` : "/api/v1";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 45000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const extractApiErrorMessage = (err, lang = "en") => {
  if (!err) {
    return lang === "en"
      ? "An unexpected error occurred."
      : "अपेक्षित नगरिएको त्रुटि भयो।";
  }

  if (err.code === "ECONNABORTED") {
    return lang === "en"
      ? "The server took too long to respond. Please try again in a moment."
      : "सर्भरबाट प्रतिक्रिया आउन धेरै समय लाग्यो। कृपया एकछिनमा पुन: प्रयास गर्नुहोस्।";
  }

  if (!err.response) {
    if (!BACKEND_ORIGIN && import.meta.env.PROD) {
      return lang === "en"
        ? "Backend API URL is not configured (missing VITE_API_BASE_URL)."
        : "ब्याकएन्ड API URL कन्फिगर गरिएको छैन (VITE_API_BASE_URL अनुपस्थित छ)।";
    }
    return lang === "en"
      ? "Unable to reach the legal assistant server. Please check your internet connection or try again shortly."
      : "कानूनी सहायक सर्भरमा जडान गर्न सकिएन। कृपया इन्टरनेट जडान जाँच गर्नुहोस् वा केही बेरमा पुन: प्रयास गर्नुहोस्।";
  }

  const detail = err.response?.data?.detail || err.response?.data?.error || err.response?.data?.message;
  if (typeof detail === "string" && detail.trim()) {
    return detail;
  }

  return lang === "en"
    ? `Request failed (HTTP ${err.response.status}). Please try again.`
    : `अनुरोध असफल भयो (HTTP ${err.response.status})। कृपया पुन: प्रयास गर्नुहोस्।`;
};

const buildChatPayload = (query, options = {}) => {
  const {
    history = [],
    topK = 5,
    legalCategory = null,
    language = "en",
  } = options;

  const cleanHistory = Array.isArray(history)
    ? history
        .filter((m) => m && (m.role === "user" || m.role === "assistant") && typeof m.content === "string" && !m.error)
        .slice(-10)
        .map((m) => ({ role: m.role, content: m.content }))
    : [];

  return {
    query,
    history: cleanHistory,
    top_k: topK,
    legal_category: legalCategory,
    language,
  };
};

export const askQuestion = async (query, optionsOrHistory = {}) => {
  const options = Array.isArray(optionsOrHistory) ? { history: optionsOrHistory } : optionsOrHistory;
  const response = await apiClient.post("/ask", buildChatPayload(query, options));
  return response.data;
};

export const postChat = async (query, options = {}) => {
  const response = await apiClient.post("/chat/", buildChatPayload(query, options));
  return response.data;
};

export const uploadDocument = async (file) => {
  const formData = new FormData();
  formData.append("file", file);
  const response = await apiClient.post("/upload/", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return response.data;
};

export const getAdvisors = async (params = {}) => {
  // Support optional filters: district, language, specialization, mode
  const response = await apiClient.get("/advisor/", { params });
  return response.data;
};

export const getLLMHealth = async () => {
  const healthBase = BACKEND_ORIGIN || "";
  const response = await axios.get(`${healthBase}/health/llm`, { timeout: 15000 });
  return response.data;
};

export default apiClient;
