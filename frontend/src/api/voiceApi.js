const BASE_URL = "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(
    `${BASE_URL}${path}`,
    options
  );

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));

    throw new Error(
      error.detail || `Request failed: ${response.status}`
    );
  }

  return response.json();
}

export const getSummary = () =>
  request("/dashboard/summary");

export const getConversations = () =>
  request("/dashboard/conversations");

export const getEvents = () =>
  request("/dashboard/events");

export const getIntegrations = () =>
  request("/dashboard/integrations");

export const createSession = () =>
  request("/voice/sessions", {
    method: "POST",
  });

export const closeSession = (sessionId) =>
  request(`/voice/sessions/${sessionId}`, {
    method: "DELETE",
  });

export function sendAudio(sessionId, audio) {
  const form = new FormData();

  form.append("audio", audio, "recording.wav");

  return request(
    `/voice/sessions/${sessionId}/audio`,
    {
      method: "POST",
      body: form,
    }
  );
}