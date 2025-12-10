import React from "react";
import "./Map.scss";
export default function Map({ twins = [] }) {
  return (
    <div className="map-card">
      <div className="map-placeholder">Map (placeholder)</div>
      <div className="map-legend">
        {twins.map(t => <div key={t.id} className="map-item">{t.name} - T:{t.temperature}</div>)}
      </div>
    </div>
  );
}
