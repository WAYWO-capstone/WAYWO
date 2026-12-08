// AI declaration: Below 50% AI-generated
// Logs in once per role and saves the browser session under playwright/.auth/.
// Later tests reuse a file with test.use({ storageState }) instead of the login form.

import { mkdirSync } from "node:fs";

import { test as setup, type Page } from "@playwright/test";

import { AUTH_FILES } from "./auth-files.ts";
import { createUser, type TestUser } from "../fixtures.ts";

mkdirSync("playwright/.auth", { recursive: true });

async function saveSession(page: Page, path: string, user?: TestUser) {
  await page.goto("/");
  if (user) {
    await page.evaluate((tokens) => {
      localStorage.setItem("waywo.access_token", tokens.accessToken);
      localStorage.setItem("waywo.refresh_token", tokens.refreshToken);
    }, user);
  }
  await page.context().storageState({ path });
}

setup("save the maker session", async ({ page, request }) => {
  await saveSession(page, AUTH_FILES.maker, await createUser(request, "maker"));
});

setup("save the other maker session", async ({ page, request }) => {
  await saveSession(
    page,
    AUTH_FILES.otherMaker,
    await createUser(request, "other"),
  );
});

setup("save the guest session", async ({ page }) => {
  await saveSession(page, AUTH_FILES.guest);
});
