// --------------------------------------------------
// ADT Query + Initialization Service (FULLY FIXED)
// --------------------------------------------------

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";
console.log(`[ADT] Using API base: ${API_BASE}`);

// -----------------------
// ADT Client
// -----------------------
class ADTClient {
  async getTwin(id) {
    try {
      console.log(`[ADT] Fetching twin: ${API_BASE}/adt/twins/${id}`);
      const res = await fetch(`${API_BASE}/adt/twins/${encodeURIComponent(id)}`);

      if (!res.ok) throw new Error(`HTTP ${res.status}`);

      const json = await res.json();
      console.log(`[ADT] Twin ${id} data:`, json);
      return json;

    } catch (e) {
      console.warn(`[ADT] Backend unreachable — USING MOCK for ${id}:`, e.message);

      return {
        $dtId: id,
        $metadata: { $model: "dtmi:supplychain:factory;1" },
        name: `Mock Twin ${id}`,
        status: "operational",
        telemetry: {
          temperature: 20 + Math.random() * 10
        }
      };
    }
  }

  async queryTwins(query) {
    try {
      console.log(`[ADT] Running query: ${query}`);

      const res = await fetch(`${API_BASE}/adt/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query })
      });

      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = await res.json();
      console.log(`[ADT] Query result:`, json);
      return json;

    } catch (e) {
      console.warn("[ADT] Query failed — USING MOCK list:", e.message);
      return [];
    }
  }
}

const ADT = new ADTClient();

// --------------------------------------------------
// DTDL → UI Mapping
// --------------------------------------------------
function mapModelToType(model) {
  if (!model) return "Unknown";

  const m = model.toLowerCase();

  if (m.includes("factory")) return "Factory";
  if (m.includes("shipment")) return "Shipment";
  if (m.includes("retailer")) return "Retailer";

  return "Unknown";
}

// --------------------------------------------------
// Initialization Function for App.jsx
// --------------------------------------------------
export async function initializeADT() {
  console.log("[ADT] Initializing dashboard...");

  try {
    const query = `SELECT * FROM digitaltwins`;
    const rawList = await ADT.queryTwins(query);

    console.log("[ADT] Raw twins:", rawList);

    // ------------------------------
// Convert backend twins → UI twins
// ------------------------------
const twins = rawList.map((twin) => {
  // prefer backend 'type' if present (factory/shipment/retailer/device)
  const rawType = typeof twin.type === "string" ? twin.type.toLowerCase() : "";
  let uiType;

  if (rawType === "factory") uiType = "Factory";
  else if (rawType === "shipment") uiType = "Shipment";
  else if (rawType === "retailer") uiType = "Retailer";
  else uiType = "Unknown";

  return {
    id: twin.id,
    model: twin.model_id,
    type: uiType,
    ...twin
  };
});

console.log("[ADT] Normalized twins:", twins);

// ------------------------------
// GROUP for UI
// ------------------------------
const factories = twins.filter((t) => t.type === "Factory");
const shipments = twins.filter((t) => t.type === "Shipment");
const retailers = twins.filter((t) => t.type === "Retailer");

console.log("[ADT] Factories:", factories);
console.log("[ADT] Shipments:", shipments);
console.log("[ADT] Retailers:", retailers);

return { factories, shipments, retailers };


  } catch (e) {
    console.error("[ADT] Initialization FAILED:", e);
    return { factories: [], shipments: [], retailers: [] };
  }
}

export default ADT;
