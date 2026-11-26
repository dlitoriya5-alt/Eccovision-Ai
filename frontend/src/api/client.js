import axios from "axios";

export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"
).replace(/\/+$/, "");

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
});

export function resolveImageUrl(imageUrl) {
  if (!imageUrl) return "";
  if (imageUrl.startsWith("http://") || imageUrl.startsWith("https://")) {
    return imageUrl;
  }
  const normalizedPath = imageUrl.startsWith("/") ? imageUrl : `/${imageUrl}`;
  return `${API_BASE_URL}${normalizedPath}`;
}

export function normalizeApiError(error) {
  if (axios.isAxiosError(error)) {
    const status = error.response?.status ?? 0;
    const data = error.response?.data;

    if (data && typeof data === "object") {
      return {
        status,
        code: data.error || "api_error",
        message:
          data.detail ||
          error.message ||
          "An unexpected error occurred while communicating with the server.",
      };
    }

    if (error.code === "ECONNABORTED") {
      return {
        status: 504,
        code: "request_timeout",
        message: "The request timed out. Please try again.",
      };
    }

    if (!error.response) {
      return {
        status: 0,
        code: "network_error",
        message: `Cannot reach EcoVision AI backend at ${API_BASE_URL}. Ensure the FastAPI server is running.`,
      };
    }

    return {
      status,
      code: "http_error",
      message: error.message || `Request failed with status ${status}.`,
    };
  }

  return {
    status: 0,
    code: "unknown_error",
    message: error?.message || "An unexpected error occurred.",
  };
}
