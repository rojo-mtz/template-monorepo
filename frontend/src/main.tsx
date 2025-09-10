import "@/env";

import { StrictMode } from "react";
import ReactDOM from "react-dom/client";

import "./styles.css";
import { App } from "./app";

// Render the app
const rootElement = document.getElementById("app");
if (rootElement && !rootElement.innerHTML) {
  const root = ReactDOM.createRoot(rootElement);
  root.render(
    <StrictMode>
      <App />
    </StrictMode>,
  );
}
