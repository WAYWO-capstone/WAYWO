// A saved session opens the app already logged in. The test never opens the login form.

import { expect, test } from "@playwright/test";

import { authFiles } from "./auth-files.ts";

test.use({ storageState: authFiles.maker });

test("maker is already logged in", async ({ page }) => {
  await page.goto("/home");

  await expect(
    page.getByRole("button", { name: "Open profile menu" }),
  ).toBeVisible();
  await expect(page).not.toHaveURL(/\/login/);
  await expect(page.getByLabel("Email or username")).toHaveCount(0);
});
