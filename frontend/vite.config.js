import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Vite config. The dev server binds to all interfaces so it is reachable
// from outside the EC2 instance during development.
export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
  },
});
