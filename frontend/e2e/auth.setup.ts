// Logs in once per role and saves the browser session under playwright/.auth/.
// Later tests reuse a file with test.use({ storageState }) instead of the login form.

import { mkdirSync } from "node:fs";

import { test as setup, type Page } from "@playwright/test";

import { createUser, type TestUser } from "./fixtures";

export const authFiles = {
  maker: "playwright/.auth/maker.json",
  otherMaker: "playwright/.auth/other-maker.json",
  guest: "playwright/.auth/guest.json",
} as const;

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
  await saveSession(page, authFiles.maker, await createUser(request, "maker"));
});

setup("save the other maker session", async ({ page, request }) => {
  await saveSession(
    page,
    authFiles.otherMaker,
    await createUser(request, "other"),
  );
});

setup("save the guest session", async ({ page }) => {
  await saveSession(page, authFiles.guest);
});
