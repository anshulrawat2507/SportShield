import { useEffect, useState } from "react";
import { BarChart3, Brain, Cloud, FileText, Network, Radar, Shield, Upload } from "lucide-react";
import { api } from "./api/client.js";
import Dashboard from "./pages/Dashboard.jsx";
import RegisterAsset from "./pages/RegisterAsset.jsx";
import ScanInternet from "./pages/ScanInternet.jsx";
import DetectionDetails from "./pages/DetectionDetails.jsx";
import PropagationGraph from "./pages/PropagationGraph.jsx";
import Reports from "./pages/Reports.jsx";
import AIStatus from "./pages/AIStatus.jsx";
import CloudStatus from "./pages/CloudStatus.jsx";

const nav = [
  ["dashboard", "Dashboard", BarChart3],
  ["register", "Register Asset", Upload],
  ["scan", "Scan Internet", Radar],
  ["details", "Detection Details", Shield],
  ["graph", "Propagation Graph", Network],
  ["reports", "Reports", FileText],
  ["ai", "AI Status", Brain],
  ["cloud", "Cloud Status", Cloud]
];

export default function App() {
  const [page, setPage] = useState("dashboard");
  const [selectedDetection, setSelectedDetection] = useState(null);
  const [state, setState] = useState({ assets: [], detections: [], ai: null, gemini: null, cloud: null });

  const refresh = async () => {
    const [assets, detections, ai, gemini, cloud] = await Promise.all([
      api.assets().catch(() => []),
      api.detections().catch(() => []),
      api.aiStatus().catch(() => null),
      api.geminiStatus().catch(() => null),
      api.cloudStatus().catch(() => null)
    ]);
    setState({ assets, detections, ai, gemini, cloud });
  };

  useEffect(() => { refresh(); }, []);

  const openDetection = (id) => {
    setSelectedDetection(id);
    setPage("details");
  };

  const props = { state, refresh, openDetection, selectedDetection, setSelectedDetection };
  const pages = {
    dashboard: <Dashboard {...props} />,
    register: <RegisterAsset {...props} />,
    scan: <ScanInternet {...props} />,
    details: <DetectionDetails {...props} />,
    graph: <PropagationGraph {...props} />,
    reports: <Reports {...props} />,
    ai: <AIStatus {...props} />,
    cloud: <CloudStatus {...props} />
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <Shield size={28} />
          <div>
            <strong>SportShield</strong>
            <span>AI Media Intelligence</span>
          </div>
        </div>
        <nav>
          {nav.map(([id, label, Icon]) => (
            <button key={id} className={page === id ? "active" : ""} onClick={() => setPage(id)}>
              <Icon size={18} />
              {label}
            </button>
          ))}
        </nav>
        <div className="status-strip">
          <span>Gemini</span>
          <strong>{state.gemini?.configured ? "Configured" : "Fallback"}</strong>
          <small>{state.gemini?.model || "gemini-2.5-flash-lite"}</small>
        </div>
      </aside>
      <main>{pages[page]}</main>
    </div>
  );
}
