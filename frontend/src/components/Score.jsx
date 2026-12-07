export default function Score({ value }) {
  const tone = value >= 65 ? "high" : value >= 40 ? "mid" : "low";
  return (
    <div className={"score score-" + tone} style={{ "--pct": value + "%" }} aria-label={`Match ${value} out of 100`}>
      <span>{value}</span>
    </div>
  );
}
