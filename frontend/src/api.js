// All communication with the BACKEND happens here.
// The frontend NEVER talks to the database directly — it only calls the
// backend HTTP API, whose base URL comes from the VITE_API_URL env var.

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function addName(name) {
  const res = await fetch(`${API_URL}/api/names`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  return res.json();
}

export async function listNames() {
  const res = await fetch(`${API_URL}/api/names`);
  if (!res.ok) {
    throw new Error(`Request failed (${res.status})`);
  }
  return res.json();
}
