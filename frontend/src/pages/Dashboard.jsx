import Badge from "../components/Badge.jsx";
import DetectionTable from "../components/DetectionTable.jsx";
import MetricCard from "../components/MetricCard.jsx";

export default function Dashboard({ state, openDetection }) {
  const unauthorized = state.detections.filter((d) => d.authorization_status === "Unauthorized").length;
  const suspicious = state.detections.filter((d) => d.authorization_status === "Suspicious").length;
  const avg = state.detections.length
    ? Math.round((state.detections.reduce((sum, d) => sum + d.final_confidence, 0) / state.detections.length) * 100)
    : 0;
  const highRisk = state.detections.filter((d) => ["High", "Critical"].includes(d.risk_category)).length;

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>AI Media Provenance & Piracy Detection Graph</h1>
          <p>Register official sports media, scan simulated social posts, and turn raw CV matches into Gemini-powered evidence.</p>
        </div>
        <div className="header-badges">
          <Badge tone="good">Cloud Run ready</Badge>
          <Badge tone={state.gemini?.configured ? "good" : "warn"}>{state.gemini?.message || "Gemini status loading"}</Badge>
        </div>
      </header>

      <section className="metrics-grid">
        <MetricCard label="Registered Assets" value={state.assets.length} sub="Official images and videos" />
        <MetricCard label="Scanned Posts" value={state.detections.length ? state.detections.length + "+" : 0} sub="Simulated social web" />
        <MetricCard label="Unauthorized" value={unauthorized} sub="Takedown candidates" />
        <MetricCard label="Suspicious" value={suspicious} sub="Needs media-team review" />
        <MetricCard label="High-Risk Matches" value={highRisk} sub="Gemini High/Critical" />
        <MetricCard label="Avg Confidence" value={`${avg}%`} sub="Hybrid score" />
      </section>

      <section className="panel">
        <div className="panel-title">
          <h2>Two-Layer AI Pipeline</h2>
          <span>{state.ai?.model_name || "Computer vision model loading"}</span>
        </div>
        <div className="pipeline">
          <div><strong>Layer 1</strong><span>OpenCV visual embeddings, perceptual hashes, video keyframes, cosine similarity</span></div>
          <div><strong>Layer 2</strong><span>{state.gemini?.model || "gemini-2.5-flash-lite"} explains risk and evidence</span></div>
          <div><strong>Cloud</strong><span>{state.cloud?.deployment_target || "Google Cloud deployment ready"}</span></div>
        </div>
      </section>

      <section className="panel">
        <div className="panel-title">
          <h2>Recent Detections</h2>
          <span>Click a row to review evidence</span>
        </div>
        <DetectionTable detections={state.detections.slice(0, 8)} onOpen={openDetection} />
      </section>
    </div>
  );
}
