import { useEffect, useState } from "react";
import { Background, Controls, MarkerType, ReactFlow } from "@xyflow/react";
import { api } from "../api/client.js";

const nodeStyle = (status) => {
  const base = {
    borderRadius: 8,
    padding: 12,
    width: 260,
    minHeight: 78,
    fontSize: 13,
    lineHeight: 1.35,
    whiteSpace: "normal",
    boxShadow: "0 8px 22px rgba(16, 24, 40, .10)"
  };
  if (status === "Unauthorized") return { ...base, border: "2px solid #d92d20", background: "#fff5f4" };
  if (status === "Suspicious") return { ...base, border: "2px solid #f79009", background: "#fff8ed" };
  if (status === "Authorized") return { ...base, border: "2px solid #039855", background: "#effff6" };
  return { ...base, border: "2px solid #2757d8", background: "#f4f7ff", fontWeight: 700 };
};

const nodeLabel = (node) => {
  if (node.type === "asset") {
    return (
      <div className="flow-node">
        <strong>{node.data.label}</strong>
        <span>{node.data.status}</span>
      </div>
    );
  }
  return (
    <div className="flow-node">
      <strong>{node.data.label}</strong>
      <span>{node.data.status} · {node.data.risk}</span>
      <small>{Math.round((node.data.confidence || 0) * 100)}% confidence</small>
    </div>
  );
};

export default function PropagationGraph({ state, openDetection }) {
  const [assetId, setAssetId] = useState("");
  const [graph, setGraph] = useState({ nodes: [], edges: [] });

  useEffect(() => {
    const id = assetId || state.assets[0]?.asset_id;
    if (!id) return;
    setAssetId(id);
    api.graph(id).then((data) => {
      const positionedNodes = data.nodes.map((node, index) => {
        if (node.type === "asset") {
          return { ...node, position: { x: 60, y: 270 } };
        }
        const postIndex = index - 1;
        const column = postIndex % 3;
        const row = Math.floor(postIndex / 3);
        return {
          ...node,
          position: { x: 440 + column * 340, y: 90 + row * 185 }
        };
      });
      setGraph({
        nodes: positionedNodes.map((n) => ({
          ...n,
          style: nodeStyle(n.data.status),
          data: { ...n.data, label: nodeLabel(n) }
        })),
        edges: data.edges.map((e) => ({
          ...e,
          type: "smoothstep",
          label: e.label,
          animated: false,
          style: { stroke: "#486581", strokeWidth: 2 },
          labelBgPadding: [8, 5],
          labelBgBorderRadius: 6,
          labelBgStyle: { fill: "#ffffff", fillOpacity: 0.96 },
          labelStyle: { fill: "#243b53", fontSize: 12, fontWeight: 700 },
          markerEnd: { type: MarkerType.ArrowClosed, color: "#486581" }
        }))
      });
    });
  }, [assetId, state.assets, state.detections]);

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Propagation Graph</h1>
          <p>Visualize how official media spreads into authorized, suspicious, and unauthorized social posts.</p>
        </div>
        <select value={assetId} onChange={(e) => setAssetId(e.target.value)}>
          {state.assets.map((asset) => <option key={asset.asset_id} value={asset.asset_id}>{asset.name}</option>)}
        </select>
      </header>
      <section className="graph-panel">
        <ReactFlow
          nodes={graph.nodes}
          edges={graph.edges}
          fitView
          fitViewOptions={{ padding: 0.22 }}
          defaultEdgeOptions={{ type: "smoothstep" }}
          minZoom={0.35}
          maxZoom={1.4}
          onNodeClick={(_, node) => node.data.result_id && openDetection(node.data.result_id)}
        >
          <Background />
          <Controls />
        </ReactFlow>
      </section>
    </div>
  );
}
