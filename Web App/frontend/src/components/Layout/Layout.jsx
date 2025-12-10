import React from "react";
import "./Layout.scss";
export default function Layout({ children }) {
  return (
    <div className="app-root">
      <div className="app-shell">
        {children}
      </div>
    </div>
  );
}
