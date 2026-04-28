import { useMemo, useState } from "react";
import { api } from "../api/client.js";
import DetectionTable from "../components/DetectionTable.jsx";
import MetricCard from "../components/MetricCard.jsx";

export default function ScanInternet({ state, refresh, openDetection }) {
  const [busy, setBusy] = useState(false);
  const [summary, setSummary] = useState(null);
  const [filter, setFilter] = useState("All");

  const run = async () => {
    setBusy(true);
    try {
      const result = await api.runScan();
      setSummary(result);
      await refresh();
    } finally {
      setBusy(false);
    }
  };

  const filtered = useMemo(() => filter === "All" ? state.detections : state.detections.filter((d) => d.authorization_status === filter || d.risk_category === filter || d.platform === filter), [state.detections, filter]);
  const choices = ["All", "Unauthorized", "Suspicious", "High", "Critical", ...new Set(state.detections.map((d) => d.platform))];

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Simulated Internet Scan</h1>
          <p>Seed edited copies, scan sample social posts, and call Gemini only after suspicious visual matches are found.</p>
        </div>
        <button className="primary" disabled={busy || !state.assets.length} onClick={run}>{busy ? "Scanning..." : "Run Simulated Scan"}</button>
      </header>

      <section className="metrics-grid">
        <MetricCard label="Posts Scanned" value={summary?.posts_scanned || 0} />
        <MetricCard label="Matches Found" value={summary?.matches_found || state.detections.length} />
        <MetricCard label="Unauthorized" value={summary?.unauthorized || state.detections.filter((d) => d.authorization_status === "Unauthorized").length} />
        <MetricCard label="Suspicious" value={summary?.suspicious || state.detections.filter((d) => d.authorization_status === "Suspicious").length} />
      </section>

      <section className="panel">
        <div className="panel-title">
          <h2>Detection Results</h2>
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>{choices.map((c) => <option key={c}>{c}</option>)}</select>
        </div>
        <DetectionTable detections={filtered} onOpen={openDetection} />
      </section>
    </div>
  );
}
