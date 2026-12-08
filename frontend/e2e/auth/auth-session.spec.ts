// AI declaration: Below 50% AI-generated
// A saved session opens the app already logged in. The test never opens the login form.

import { expect, test } from "@playwright/test";

import { AUTH_FILES } from "./auth-files.ts";

test.use({ storageState: AUTH_FILES.maker });

test("maker is already logged in", async ({ page }) => {
  await page.goto("/home");

  await expect(
    page.getByRole("button", { name: "Open profile menu" }),
  ).toBeVisible();
  await expect(page).not.toHaveURL(/\/login/);
  await expect(page.getByLabel("Email or username")).toHaveCount(0);
});
