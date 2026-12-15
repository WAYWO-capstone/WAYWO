// AI declaration: Below 50% AI-generated
import { expect, test } from "@playwright/test";

import { AUTH_FILES } from "../auth/auth-files.ts";
import { uniqueName } from "../fixtures.ts";

test.use({ storageState: AUTH_FILES.maker });

test("a saved draft is visible only to its maker", async ({ page, browser }) => {
  const title = uniqueName(`Draft shelf ${Date.now()}`);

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

  for (const session of [AUTH_FILES.guest, AUTH_FILES.otherMaker]) {
    const visitorContext = await browser.newContext({ storageState: session });
    const visitor = await visitorContext.newPage();
    await visitor.goto(href!);
    await expect(visitor.getByRole("alert")).toContainText("you do not have access");
    await expect(visitor.getByRole("heading", { name: title })).toHaveCount(0);
    await visitorContext.close();
  }
});

test("an autosaved edit is still there after a reload", async ({ page }) => {
  const title = uniqueName(`Autosave shelf`);
  const edited = "Sanded the boards and checked the fit.";

  await page.goto("/create-project");
  await page.getByLabel(/Project title/).fill(title);
  await page.getByLabel(/Summary/).fill("A small shelf");
  await page.getByLabel(/Description/).fill("Cut the boards.");

  const created = page.waitForResponse(
    (response) =>
      response.request().method() === "POST" &&
      response.url().endsWith("/projects") &&
      response.ok(),
  );
  await page.getByRole("combobox", { name: "Search categories" }).click();
  await page.getByRole("option", { name: "Woodworking" }).click();
  await created;
  await expect(page).toHaveURL(/projectId=/);

  const saved = page.waitForResponse(
    (response) => response.url().includes("/autosave") && response.ok(),
  );
  await page.getByLabel(/Description/).fill(edited);
  await saved;

  await page.reload();
  await expect(page.getByLabel(/Project title/)).toHaveValue(title);
  await expect(page.getByLabel(/Description/)).toHaveValue(edited);
});

test("a published project is visible logged out", async ({ page, browser }) => {
  const title = uniqueName(`Published shelf`);

  await page.goto("/create-project");
  await page.getByLabel(/Project title/).fill(title);
  await page.getByLabel(/Summary/).fill("A small shelf");
  await page.getByLabel(/Description/).fill("Cut and sand the boards.");
  await page.getByRole("combobox", { name: "Search categories" }).click();
  await page.getByRole("option", { name: "Woodworking" }).click();
  await page.getByRole("button", { name: "Publish", exact: true }).click();

  await expect(page).toHaveURL(/\/view-project\?projectId=/);
  await expect(page.getByRole("heading", { name: title })).toBeVisible();

  for (const session of [AUTH_FILES.guest, AUTH_FILES.otherMaker]) {
    const visitorContext = await browser.newContext({ storageState: session });
    const visitor = await visitorContext.newPage();
    await visitor.goto(page.url());
    await expect(visitor.getByRole("heading", { name: title })).toBeVisible();
    await visitorContext.close();
  }
});
