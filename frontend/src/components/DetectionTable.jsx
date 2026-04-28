import Badge from "./Badge.jsx";

const toneFor = (status) => {
  if (status === "Unauthorized" || status === "Critical") return "danger";
  if (status === "Suspicious" || status === "High") return "warn";
  if (status === "Authorized" || status === "Low") return "good";
  return "neutral";
};

export default function DetectionTable({ detections = [], onOpen }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Post</th>
            <th>Matched Asset</th>
            <th>Platform</th>
            <th>Match</th>
            <th>Confidence</th>
            <th>Gemini Risk</th>
            <th>Status</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {detections.map((d) => (
            <tr key={d.result_id} onClick={() => onOpen?.(d.result_id)}>
              <td>{d.username}</td>
              <td>{d.asset_name || d.asset_id}</td>
              <td>{d.platform}</td>
              <td>{d.match_type}</td>
              <td>{Math.round(d.final_confidence * 100)}%</td>
              <td><Badge tone={toneFor(d.risk_category)}>{d.risk_category}</Badge></td>
              <td><Badge tone={toneFor(d.authorization_status)}>{d.authorization_status}</Badge></td>
              <td>{d.suggested_action}</td>
            </tr>
          ))}
          {!detections.length && (
            <tr>
              <td colSpan="8" className="empty">No detections yet. Register an asset, then run a simulated scan.</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
