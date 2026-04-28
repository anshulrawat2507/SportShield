export default function MetricCard({ label, value, sub }) {
  return (
    <section className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
      {sub && <small>{sub}</small>}
    </section>
  );
}
