import Badge from "../components/Badge.jsx";

export default function AIStatus({ state }) {
  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>AI Status</h1>
          <p>SportShield uses computer vision for detection and Gemini for risk explanation and evidence summaries.</p>
        </div>
      </header>
      <section className="status-grid">
        <div className="panel">
          <div className="panel-title"><h2>Computer Vision AI Similarity Engine</h2><Badge tone="good">Server-side</Badge></div>
          <div className="detail-grid">
            <div><span>Model</span><code>{state.ai?.model_name}</code></div>
            <div><span>Mode</span><code>{state.ai?.mode}</code></div>
            <div><span>Embedding size</span><code>{state.ai?.embedding_size}</code></div>
            <div><span>Use</span><code>image/video visual fingerprinting</code></div>
          </div>
        </div>
        <div className="panel">
          <div className="panel-title"><h2>Google AI Gemini Evidence Analyst</h2><Badge tone={state.gemini?.configured ? "good" : "warn"}>{state.gemini?.configured ? "Configured" : "Fallback"}</Badge></div>
          <div className="detail-grid">
            <div><span>Primary model</span><code>{state.gemini?.model}</code></div>
            <div><span>Report model</span><code>{state.gemini?.report_model}</code></div>
            <div><span>Free-tier mode</span><code>{state.gemini?.mode}</code></div>
            <div><span>Secret exposed</span><code>{String(state.gemini?.key_exposed)}</code></div>
          </div>
        </div>
      </section>
      <section className="panel"><p className="privacy">Media is processed through a hybrid AI pipeline. Computer vision similarity runs server-side. Gemini is used for explanation and evidence generation. No secrets are exposed to the browser.</p></section>
    </div>
  );
}
