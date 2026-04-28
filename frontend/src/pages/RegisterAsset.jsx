import { useState } from "react";
import { api } from "../api/client.js";
import Badge from "../components/Badge.jsx";

const platforms = ["YouTube", "Official Website", "Instagram", "Facebook", "X/Twitter", "Telegram"];

export default function RegisterAsset({ state, refresh }) {
  const [busy, setBusy] = useState(false);
  const [created, setCreated] = useState(null);
  const [allowed, setAllowed] = useState(["YouTube", "Official Website"]);

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    const form = new FormData(event.currentTarget);
    form.set("allowed_platforms", JSON.stringify(allowed));
    form.set("tags", JSON.stringify((form.get("tags") || "").split(",").map((s) => s.trim()).filter(Boolean)));
    try {
      const result = await api.uploadAsset(form);
      setCreated(result);
      await refresh();
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Register Official Media</h1>
          <p>Generate SHA-256, perceptual hash, CV AI embedding, video keyframe fingerprints, and a C2PA-inspired manifest.</p>
        </div>
        <Badge tone={state.gemini?.configured ? "good" : "warn"}>{state.gemini?.mode || "Gemini status"}</Badge>
      </header>

      <form className="form-panel" onSubmit={submit}>
        <label>Official image or video<input name="file" type="file" accept="image/*,video/*" required /></label>
        <div className="form-grid">
          <label>Owner / league / team<input name="owner" defaultValue="National Sports League" required /></label>
          <label>Creator / uploader<input name="creator" defaultValue="Official Media Desk" required /></label>
          <label>License type<input name="license_type" defaultValue="Official highlights license" /></label>
          <label>Tags<input name="tags" defaultValue="final, highlight, official" /></label>
        </div>
        <label>Description<textarea name="description" defaultValue="Official match media registered for provenance and piracy monitoring." /></label>
        <div className="check-grid">
          {platforms.map((platform) => (
            <label key={platform} className="check">
              <input type="checkbox" checked={allowed.includes(platform)} onChange={(e) => setAllowed((prev) => e.target.checked ? [...prev, platform] : prev.filter((p) => p !== platform))} />
              {platform}
            </label>
          ))}
        </div>
        <button className="primary" disabled={busy}>{busy ? "Fingerprinting media..." : "Register Asset"}</button>
      </form>

      {created && (
        <section className="panel success">
          <div className="panel-title">
            <h2>Fingerprint & Provenance Created</h2>
            <Badge tone="good">Asset ID {created.asset_id}</Badge>
          </div>
          <div className="detail-grid">
            <div><span>SHA-256</span><code>{created.sha256}</code></div>
            <div><span>Perceptual Hash</span><code>{created.perceptual_hash || "video keyframe hashes"}</code></div>
            <div><span>CV AI Model</span><code>{created.ai_model}</code></div>
            <div><span>Embedding</span><code>{created.embedding_size} dimensions generated</code></div>
            <div><span>Manifest</span><code>{created.manifest.simulated_signature}</code></div>
            <div><span>Gemini</span><code>{created.manifest.gemini_config.message}</code></div>
          </div>
        </section>
      )}
    </div>
  );
}
