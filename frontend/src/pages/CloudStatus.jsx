import Badge from "../components/Badge.jsx";

export default function CloudStatus({ state }) {
  const cloud = state.cloud || {};
  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Cloud Status</h1>
          <p>Local demo mode with a clean path to Google Cloud Run, Cloud Storage, Firestore, and Secret Manager.</p>
        </div>
        <Badge tone="good">{cloud.deployment_target || "Cloud Run ready"}</Badge>
      </header>
      <section className="panel">
        <div className="detail-grid">
          <div><span>Application environment</span><code>{cloud.app_env}</code></div>
          <div><span>Google Cloud project</span><code>{cloud.google_cloud_project || "set GOOGLE_CLOUD_PROJECT"}</code></div>
          <div><span>Region</span><code>{cloud.google_cloud_region}</code></div>
          <div><span>Storage mode</span><code>{cloud.storage?.mode}</code></div>
          <div><span>Database mode</span><code>{cloud.database?.mode}</code></div>
          <div><span>Cloud ready</span><code>{String(cloud.cloud_ready)}</code></div>
        </div>
      </section>
      <section className="panel"><p className="privacy">{cloud.privacy_note}</p></section>
    </div>
  );
}
