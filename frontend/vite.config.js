// vite.config.js
// Vite configuration for the React frontend
//
// The proxy setting is important!
// It forwards requests from the React app (localhost:5173)
// to the FastAPI backend (localhost:8000).
// This means in our React code we can call fetch("/api/chat")
// without worrying about CORS issues during development.

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // Any request starting with /api or /health is forwarded to FastAPI
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/health": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
