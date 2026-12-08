const base = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

export async function request(path, { token, body, method = "GET", signal } = {}) {
  const headers = { Accept: "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  const form = body instanceof URLSearchParams;
  if (body && !form) headers["Content-Type"] = "application/json";
  let response;
  try {
    response = await fetch(`${base}${path}`, {
      method, headers, signal, body: !body || form ? body : JSON.stringify(body),
    });
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new Error("AURA could not reach the API. Check that the backend is running.");
  }
  const result = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = result.detail;
    const message = Array.isArray(detail)
      ? detail.map((issue) => issue.msg.replace(/^Value error, /, "")).join(" ")
      : detail;
    const error = new Error(message || "AURA could not finish the request. Please try again.");
    error.status = response.status;
    throw error;
  }
  return result;
}

export const workspace = "/api/v1";
