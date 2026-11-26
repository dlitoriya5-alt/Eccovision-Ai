import { apiClient, normalizeApiError } from "./client";

async function unwrap(promise) {
  try {
    const response = await promise;
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}

export function getHealth() {
  return unwrap(apiClient.get("/api/health"));
}

export function analyzeWasteImage(file) {
  const formData = new FormData();
  formData.append("file", file);
  return unwrap(apiClient.post("/api/waste/analyze", formData));
}

export function getWasteHistory({ limit = 20, offset = 0 } = {}) {
  return unwrap(
    apiClient.get("/api/waste/history", {
      params: { limit, offset },
    })
  );
}

export function getEcoPointsSummary({ limit = 10 } = {}) {
  return unwrap(
    apiClient.get("/api/ecopoints/summary", {
      params: { limit },
    })
  );
}

export function createEcoActivity({ activity_type, description, reference_id }) {
  const payload = {
    activity_type,
    description,
    ...(reference_id ? { reference_id } : {}),
  };
  return unwrap(apiClient.post("/api/ecopoints/activities", payload));
}

export function getAnalyticsSummary({ recent_limit = 10 } = {}) {
  return unwrap(
    apiClient.get("/api/analytics/summary", {
      params: { recent_limit },
    })
  );
}

export function sendChatMessage(message) {
  return unwrap(apiClient.post("/api/chat", { message }));
}
