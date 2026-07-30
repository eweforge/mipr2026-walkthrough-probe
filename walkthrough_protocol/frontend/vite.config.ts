import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Frontend served by FastAPI from /. In dev, proxy /api and /ws to backend.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8765",
      "/ws": {
        target: "ws://localhost:8765",
        ws: true,
      },
    },
  },
  build: {
    outDir: "dist",
    emptyOutDir: true,
  },
});
