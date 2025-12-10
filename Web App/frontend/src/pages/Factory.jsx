import React from "react";
export default function Factory({ lines = [], setFactoryLinesData = () => {} }) {
  return (
    <div className="factory">
      <h2>Factory Lines</h2>
      <div className="lines-list">
        {lines.map(l => (
          <div key={l.id} className="card">
            <h4>{l.name}</h4>
            <div>Throughput: {l.throughput ?? "-"}</div>
            <div>Assets: {(l.assets || []).length}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
