import * as signalR from "@microsoft/signalr";

let connection = null;
let subscribers = [];

export function subscribe(callback) {
  subscribers.push(callback);
  return () => {
    subscribers = subscribers.filter(fn => fn !== callback);
  };
}

export async function startRealSignalR() {
  try {
    const negotiateUrl = import.meta.env.VITE_SIGNALR_NEGOTIATE;

    console.log("[SignalR] Negotiating via Function App:", negotiateUrl);

    // 1️⃣ Negotiate with your Azure Function App
    const negotiateRes = await fetch(negotiateUrl, {
      method: "POST"
    });

    if (!negotiateRes.ok) {
      throw new Error(`Negotiate failed: ${negotiateRes.status}`);
    }

    const { url, accessToken } = await negotiateRes.json();

    // 2️⃣ Connect to Azure SignalR using negotiated token
    connection = new signalR.HubConnectionBuilder()
      .withUrl(url, {
        accessTokenFactory: () => accessToken
      })
      .withAutomaticReconnect()
      .configureLogging(signalR.LogLevel.Information)
      .build();

    // 3️⃣ Listen to events
    connection.on("telemetry", msg => {
      console.log("[SignalR] Telemetry:", msg);
      subscribers.forEach(fn => fn(msg));
    });

    connection.on("twin-update", msg => {
      console.log("[SignalR] Twin update:", msg);
      subscribers.forEach(fn => fn(msg));
    });

    connection.onreconnecting(() =>
      console.log("[SignalR] Reconnecting...")
    );
    connection.onreconnected(() =>
      console.log("[SignalR] Reconnected")
    );
    connection.onclose(() =>
      console.log("[SignalR] Connection closed")
    );

    // 4️⃣ Start WebSocket connection
    await connection.start();
    console.log("[SignalR] Connected successfully");

  } catch (err) {
    console.error("[SignalR] Connection failed:", err);
  }
}

export async function stopRealSignalR() {
  if (connection) {
    await connection.stop();
    connection = null;
    console.log("[SignalR] Disconnected");
  }
}
