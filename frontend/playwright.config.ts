import { defineConfig } from "@playwright/test";

// Smoke E2E: requires both servers running (backend :8000, frontend :3000).
// Run with `npm run test:e2e` after `npm run dev` + backend up.
export default defineConfig({
  testDir: "./__tests__/e2e",
  use: { baseURL: "http://localhost:3000" },
  reporter: "list",
});
