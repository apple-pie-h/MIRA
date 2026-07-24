import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export const askQuestion = async (query, history = []) => {
  const response = await apiClient.post("/ask", { query, history });
  return response.data;
};

export const postChat = async (query, topK = 5, legalCategory = null) => {
  const response = await apiClient.post("/chat/", { query, top_k: topK, legal_category: legalCategory });
  return response.data;
};

export const uploadDocument = async (file) => {
  const formData = new FormData();
  formData.append("file", file);
  const response = await apiClient.post("/upload", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return response.data;
};

export const getAdvisors = async (params = {}) => {
  // Support optional filters: district, language, specialization, mode
  const response = await apiClient.get("/advisor", { params });
  return response.data;
};

export const getLLMHealth = async () => {
  const response = await axios.get(`${API_BASE_URL.replace("/api/v1", "")}/health/llm`);
  return response.data;
};

export default apiClient;
