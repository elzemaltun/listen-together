import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// During development the page is served by Vite (port 5173) and the API by
// FastAPI (port 8000). Vite forwards these paths to the backend, so the browser
// only ever talks to one address. Later, nginx does the same job.
const backend = "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/rooms": { target: backend, ws: true },
      "/catalogue": backend,
      "/audio": backend,
    },
  },
});
