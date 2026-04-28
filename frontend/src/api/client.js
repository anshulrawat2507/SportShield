const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const apiBase = API_BASE;

export const api = {
  assets: () => request("/assets"),
  asset: (id) => request(`/assets/${id}`),
  manifest: (id) => request(`/assets/${id}/manifest`),
  uploadAsset: (formData) => request("/assets/upload", { method: "POST", body: formData }),
  runScan: () => request("/scan/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ generate_seed: true }) }),
  detections: () => request("/scan/results"),
  detection: (id) => request(`/scan/results/${id}`),
  graph: (assetId) => request(`/graph/${assetId}`),
  report: (assetId) => request(`/reports/${assetId}`, { method: "POST" }),
  aiStatus: () => request("/ai/status"),
  geminiStatus: () => request("/ai/gemini-status"),
  cloudStatus: () => request("/cloud/status")
};
