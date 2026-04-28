import { useState } from "react";
import { api } from "../api/client.js";
import Badge from "../components/Badge.jsx";

export default function Reports({ state }) {
  const [assetId, setAssetId] = useState("");
  const [report, setReport] = useState(null);
  const [busy, setBusy] = useState(false);
  const selected = assetId || state.assets[0]?.asset_id || "";

  const generate = async () => {
    setBusy(true);
    try {
      setReport(await api.report(selected));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Evidence Reports</h1>
          <p>Generate a review/takedown packet with provenance, CV scores, Gemini explanations, and source lists.</p>
        </div>
        <div className="actions">
          <select value={selected} onChange={(e) => setAssetId(e.target.value)}>
            {state.assets.map((asset) => <option key={asset.asset_id} value={asset.asset_id}>{asset.name}</option>)}
          </select>
          <button className="primary" disabled={!selected || busy} onClick={generate}>{busy ? "Generating..." : "Generate Report"}</button>
        </div>
      </header>
      {report && (
        <section className="panel report">
          <div className="panel-title">
            <h2>Report {report.report_id.slice(0, 8)}</h2>
            <Badge tone={report.gemini_status.configured ? "good" : "warn"}>{report.gemini_status.mode}</Badge>
          </div>
          <h3>Gemini Evidence Narrative</h3>
          <p>{report.narrative.evidence_summary || report.narrative.explanation}</p>
          <h3>Asset & Provenance</h3>
          <pre>{JSON.stringify(report.provenance_manifest, null, 2)}</pre>
          <h3>Unauthorized Sources</h3>
          <pre>{JSON.stringify(report.unauthorized_sources, null, 2)}</pre>
          <button className="secondary" onClick={() => navigator.clipboard.writeText(JSON.stringify(report, null, 2))}>Export JSON</button>
        </section>
      )}
    </div>
  );
}
