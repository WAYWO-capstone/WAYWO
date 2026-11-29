// A maker saves a private draft. A guest and another maker cannot open it.

import { expect, test } from "@playwright/test";

import { authFiles } from "../auth/auth-files.ts";

test.use({ storageState: authFiles.maker });

test("a saved draft is visible only to its maker", async ({ page, browser }) => {
  const title = `Draft shelf ${Date.now()}`;

  await page.goto("/create-project");
  await page.getByLabel(/Project title/).fill(title);
  await page.getByLabel(/Summary/).fill("A small shelf");
  await page.getByLabel(/Description/).fill("Cut and sand the boards.");
  await page.getByRole("combobox", { name: "Search categories" }).click();
  await page.getByRole("option", { name: "Woodworking" }).click();
  await page.getByRole("button", { name: "Save as draft" }).click();

  await expect(page).toHaveURL(/\/projects$/);
  await page.getByRole("button", { name: "Draft projects" }).click();
  const draftLink = page.getByRole("link", { name: `View full project: ${title}` });
  await expect(draftLink).toBeVisible();
  const href = await draftLink.getAttribute("href");
  expect(href).toBeTruthy();

  for (const session of [authFiles.guest, authFiles.otherMaker]) {
    const visitorContext = await browser.newContext({ storageState: session });
    const visitor = await visitorContext.newPage();
    await visitor.goto(href!);
    await expect(visitor.getByRole("alert")).toContainText("you do not have access");
    await expect(visitor.getByRole("heading", { name: title })).toHaveCount(0);
    await visitorContext.close();
  }
});
