// AI declaration: Below 50% AI-generated
import { expect, test, type Page } from "@playwright/test";

import { AUTH_FILES } from "../auth/auth-files.ts";
import { uniqueName } from "../fixtures.ts";

test.use({ storageState: AUTH_FILES.maker });

async function publishProject(page: Page, title: string) {
  await page.goto("/create-project");
  await page.getByLabel(/Project title/).fill(title);
  await page.getByLabel(/Summary/).fill("A small shelf");
  await page.getByLabel(/Description/).fill("Cut and sand the boards.");
  await page.getByRole("combobox", { name: "Search categories" }).click();
  await page.getByRole("option", { name: "Woodworking" }).click();
  await page.getByRole("button", { name: "Publish", exact: true }).click();
  await expect(page).toHaveURL(/\/view-project\?projectId=/);
  await expect(page.getByRole("heading", { name: title })).toBeVisible();
}

async function postUpdate(page: Page, title: string, body: string) {
  await page.getByRole("link", { name: "Add update" }).click();
  await page.getByLabel(/Update title/).fill(title);
  await page.getByRole("group", { name: /Update type/ }).getByText("Progress", { exact: true }).click();
  await page.getByLabel(/Detailed content/).fill(body);
  await page.getByRole("button", { name: "Post update", exact: true }).click();
  await expect(page).toHaveURL(/\/view-project\?projectId=/);
}

test("an edited update shows the new text and the order doesn't change", async ({ page }) => {
  const project = uniqueName(`Shelf`);
  const older = `Cut the boards ${Date.now()}`;
  const newer = `Sanded the boards ${Date.now()}`;
  const edited = `Glued the boards ${Date.now()}`;
  const editedBody = "Glued the joints and let them dry.";

  await publishProject(page, project);
  await postUpdate(page, older, "Measured and cut the boards.");
  await postUpdate(page, newer, "Sanded until the edges were smooth.");

  await page.getByRole("link", { name: `Edit ${older}` }).click();
  await page.getByLabel(/Update title/).fill(edited);
  await page.getByLabel(/Detailed content/).fill(editedBody);
  await page.getByRole("button", { name: "Save & close", exact: true }).click();

  await expect(page).toHaveURL(/\/view-project\?projectId=/);
  const titles = page.getByRole("region", { name: "Updates" }).getByRole("heading", { level: 3 });
  await expect(titles).toHaveText([newer, edited]);
  await expect(page.getByRole("article", { name: edited })).toContainText(editedBody);
  await expect(page.getByRole("heading", { name: older })).toHaveCount(0);
});

test("a deleted update is gone after a reload", async ({ page }) => {
  const project = uniqueName(`Shelf`);
  const older = `Cut the boards ${Date.now()}`;
  const newer = `Sanded the boards ${Date.now()}`;

  await publishProject(page, project);
  await postUpdate(page, older, "Measured and cut the boards.");
  await postUpdate(page, newer, "Sanded until the edges were smooth.");

  await page.getByRole("article", { name: older }).getByRole("button", { name: "Delete" }).click();
  await page.getByRole("button", { name: "Delete update", exact: true }).click();

  await expect(page.getByRole("heading", { name: older })).toHaveCount(0);
  await expect(page.getByRole("heading", { name: newer })).toBeVisible();

  await page.reload();
  await expect(page.getByRole("heading", { name: older })).toHaveCount(0);
  await expect(page.getByRole("heading", { name: newer })).toBeVisible();
});
