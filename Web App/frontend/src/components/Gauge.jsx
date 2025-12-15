import React from "react";
export default function Gauge({ value = 0, min = 0, max = 100, label }) {
  const pct = Math.max(0, Math.min(100, ((value - min) / (max - min)) * 100));
  return (
    <div className="gauge">
      <div className="gauge-label">{label}</div>
      <div className="gauge-bar">
        <div className="gauge-fill" style={{ width: `${pct}%` }} />
      </div>
      <div className="gauge-value">{value}</div>
    </div>
  );
}
