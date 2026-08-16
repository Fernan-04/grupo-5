import { expect, test } from "@playwright/test";

// Smoke happy-path. Requires backend (:8000) and frontend (:3000) running.
test("carga la app y muestra el flujo", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Suite Visual Profesional" })).toBeVisible();
  await expect(page.getByLabel("Imagen de referencia")).toBeVisible();
});
