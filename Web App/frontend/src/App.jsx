import React, { useState, useEffect } from "react";
import { initializeADT } from "./services/adt";
import * as signalRService from "./services/signalRService";
import "./App.css";

export default function App() {
  const [data, setData] = useState({
    factories: [],
    shipments: [],
    retailers: []
  });

  const [loading, setLoading] = useState(true);

  // ============================================
  // EFFECT 1: Initial Load (runs once on mount)
  // ============================================
  useEffect(() => {
    async function load() {
      console.log("[App] Loading initial data...");
      try {
        const result = await initializeADT();
        console.log("[App] Initial data loaded:", result);
        setData(result || { factories: [], shipments: [], retailers: [] });
      } catch (err) {
        console.error("[App] Load error:", err);
        setData({ factories: [], shipments: [], retailers: [] });
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []); // Empty dependency = run once

  // ============================================
  // EFFECT 2: Subscribe to SignalR updates
  // ============================================
  useEffect(() => {
    console.log("[App] Setting up SignalR subscription...");

    // Subscribe to twin updates
    const unsubscribe = signalRService.subscribe((update) => {
      console.log("[App] Received SignalR update:", update);

      // Merge twin update into state
      setData((prev) => {
        const copy = JSON.parse(JSON.stringify(prev)); // deep clone

        // Find and update the twin in the appropriate category
        const updateTwin = (category) => {
          const idx = copy[category].findIndex(
            (t) => t.id === update.twinId || t.$dtId === update.twinId
          );
          if (idx !== -1) {
            // Apply patch operations from SignalR update
            if (update.patch && Array.isArray(update.patch)) {
              update.patch.forEach((op) => {
                if (op.op === "replace") {
                  // Navigate path and set value (simple version)
                  const path = op.path.replace(/^\//, ""); // remove leading /
                  copy[category][idx][path] = op.value;
                }
              });
            }
            console.log(
              `[App] Updated ${category}[${idx}]:`,
              copy[category][idx]
            );
            return true;
          }
          return false;
        };

        // Try to update in each category
        updateTwin("factories") ||
          updateTwin("shipments") ||
          updateTwin("retailers");

        return copy;
      });
    });

    // Cleanup unsubscribe on unmount
    return () => {
      console.log("[App] Cleaning up SignalR subscription");
      if (unsubscribe) unsubscribe();
    };
  }, []); // Empty dependency = set up once

  // ============================================
  // RENDER
  // ============================================
  if (loading) {
    return <div className="app">Loading dashboard...</div>;
  }

  if (!data) {
    return <div className="app">Failed to load dashboard data</div>;
  }

  return (
    <div className="app">
      <h1>Supply Chain Digital Twin Dashboard</h1>

      <section>
        <h2>Factories ({data.factories?.length || 0})</h2>
        {data.factories && data.factories.length > 0 ? (
          <ul>
            {data.factories.map((f) => (
              <li key={f.id || f.$dtId}>
                <strong>{f.name || f.$dtId}</strong> — {f.type}
                {f.status && <span> [{f.status}]</span>}
              </li>
            ))}
          </ul>
        ) : (
          <p>No factories available</p>
        )}
      </section>

      <section>
        <h2>Shipments ({data.shipments?.length || 0})</h2>
        {data.shipments && data.shipments.length > 0 ? (
          <ul>
            {data.shipments.map((s) => (
              <li key={s.id || s.$dtId}>
                <strong>{s.name || s.$dtId}</strong> — {s.type}
                {s.status && <span> [{s.status}]</span>}
              </li>
            ))}
          </ul>
        ) : (
          <p>No shipments available</p>
        )}
      </section>

      <section>
        <h2>Retailers ({data.retailers?.length || 0})</h2>
        {data.retailers && data.retailers.length > 0 ? (
          <ul>
            {data.retailers.map((r) => (
              <li key={r.id || r.$dtId}>
                <strong>{r.name || r.$dtId}</strong> — {r.type}
                {r.status && <span> [{r.status}]</span>}
              </li>
            ))}
          </ul>
        ) : (
          <p>No retailers available</p>
        )}
      </section>
    </div>
  );
}
