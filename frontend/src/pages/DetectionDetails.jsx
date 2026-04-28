import { useEffect, useState } from "react";
import { api, apiBase } from "../api/client.js";
import Badge from "../components/Badge.jsx";

export default function DetectionDetails({ state, selectedDetection }) {
  const [detail, setDetail] = useState(null);

  useEffect(() => {
    const id = selectedDetection || state.detections[0]?.result_id;
    if (id) api.detection(id).then(setDetail).catch(() => setDetail(null));
  }, [selectedDetection, state.detections]);

  if (!detail) {
    return <div className="page"><h1>Detection Details</h1><p className="empty">Run a scan and choose a detection to inspect AI evidence.</p></div>;
  }

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Detection Details</h1>
          <p>{detail.platform} post by {detail.username}: {detail.caption}</p>
          <p className="subtle">Matched official asset: {detail.asset_name || detail.asset_id}</p>
        </div>
        <Badge tone={detail.authorization_status === "Unauthorized" ? "danger" : "warn"}>{detail.authorization_status}</Badge>
      </header>

      <section className="compare">
        <div className="media-panel">
          <span>Official asset</span>
          {detail.asset_preview_url && <img src={`${apiBase}${detail.asset_preview_url}`} />}
        </div>
        <div className="media-panel">
          <span>Suspicious post preview</span>
          {detail.post_preview_url && <img src={`${apiBase}${detail.post_preview_url}`} />}
        </div>
      </section>

      <section className="panel">
        <div className="panel-title">
          <h2>AI Analysis</h2>
          <Badge tone="neutral">Final confidence {Math.round(detail.final_confidence * 100)}%</Badge>
        </div>
        <div className="score-grid">
          <div><span>CV AI similarity</span><strong>{Math.round(detail.ai_similarity * 100)}%</strong></div>
          <div><span>Perceptual hash</span><strong>{Math.round(detail.hash_similarity * 100)}%</strong></div>
          <div><span>OpenCV keyframes</span><strong>{Math.round(detail.keyframe_match * 100)}%</strong></div>
          <div><span>Provenance/platform</span><strong>{Math.round(detail.provenance_score * 100)}%</strong></div>
          <div><span>Gemini risk</span><strong>{detail.risk_category}</strong></div>
          <div><span>Recommended action</span><strong>{detail.suggested_action}</strong></div>
        </div>
        <div className="analysis-copy">
          <h3>Gemini Explanation</h3>
          <p>{detail.explanation}</p>
          <h3>Evidence Summary</h3>
          <p>{detail.evidence_summary}</p>
        </div>
      </section>

      <section className="panel">
        <div className="panel-title"><h2>Hybrid Confidence Breakdown</h2><span>Judging formula exposed in API and UI</span></div>
        <div className="bars">
          {Object.entries(detail.breakdown).map(([key, value]) => (
            <div className="bar" key={key}><span>{key.replaceAll("_", " ")}</span><i style={{ width: `${Math.round(value * 100)}%` }} /><strong>{Math.round(value * 100)} pts</strong></div>
          ))}
        </div>
      </section>
    </div>
  );
}
