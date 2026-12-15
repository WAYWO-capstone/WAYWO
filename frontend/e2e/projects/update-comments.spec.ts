// AI declaration: 50% or more AI-generated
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

async function postUpdate(page: Page, title: string) {
  await page.getByRole("link", { name: "Add update" }).click();
  await page.getByLabel(/Update title/).fill(title);
  await page
    .getByRole("group", { name: /Update type/ })
    .getByText("Progress", { exact: true })
    .click();
  await page.getByLabel(/Detailed content/).fill(`Details for ${title}.`);
  await page.getByRole("button", { name: "Post update", exact: true }).click();
  await expect(page).toHaveURL(/\/view-project\?projectId=/);
  await expect(page.getByRole("heading", { name: title })).toBeVisible();
}

async function postComment(page: Page, updateTitle: string, body: string) {
  const update = page.getByRole("article", { name: updateTitle });
  await update.getByRole("button", { name: new RegExp(`^Show comments on ${updateTitle}`) }).click();
  await update.getByRole("textbox", { name: "Write a comment" }).fill(body);
  const response = page.waitForResponse(
    (candidate) =>
      candidate.request().method() === "POST" &&
      candidate.url().includes("/comments") &&
      candidate.ok(),
  );
  await update.getByRole("button", { name: "Post comment" }).click();
  await response;
  await expect(update.getByText(body, { exact: true })).toBeVisible();
}

test("a posted comment remains under the correct update after a reload", async ({ page }) => {
  const suffix = Date.now();
  const projectTitle = uniqueName(`Comment shelf`);
  const targetUpdate = `Cut the boards ${suffix}`;
  const otherUpdate = `Sanded the boards ${suffix}`;
  const comment = `The comment for the cut update ${suffix}`;

  await publishProject(page, projectTitle);
  await postUpdate(page, targetUpdate);
  await postUpdate(page, otherUpdate);
  await postComment(page, targetUpdate, comment);

  await page.reload();
  const targetArticle = page.getByRole("article", { name: targetUpdate });
  const otherArticle = page.getByRole("article", { name: otherUpdate });
  await targetArticle
    .getByRole("button", { name: new RegExp(`^Show comments on ${targetUpdate}`) })
    .click();

  await expect(targetArticle.getByText(comment, { exact: true })).toBeVisible();
  await expect(otherArticle.getByText(comment, { exact: true })).toHaveCount(0);
});

test("deleting an update removes its comments while preserving other update comments", async ({ page }) => {
  const suffix = Date.now();
  const projectTitle = uniqueName(`Comment shelf`);
  const deletedUpdate = `Cut the boards ${suffix}`;
  const retainedUpdate = `Sanded the boards ${suffix}`;
  const deletedComment = `Comment to remove ${suffix}`;
  const retainedComment = `Comment to keep ${suffix}`;

  await publishProject(page, projectTitle);
  await postUpdate(page, deletedUpdate);
  await postUpdate(page, retainedUpdate);
  await postComment(page, deletedUpdate, deletedComment);
  await postComment(page, retainedUpdate, retainedComment);

  await page
    .getByRole("article", { name: deletedUpdate })
    .getByRole("button", { name: "Delete" })
    .click();
  await page.getByRole("button", { name: "Delete update", exact: true }).click();

  await expect(page.getByRole("heading", { name: deletedUpdate })).toHaveCount(0);
  await expect(page.getByText(deletedComment, { exact: true })).toHaveCount(0);
  await expect(
    page.getByRole("article", { name: retainedUpdate }).getByText(retainedComment, { exact: true }),
  ).toBeVisible();
});
