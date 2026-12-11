// AI declaration: 50% or more AI-generated code
import { expect, test } from "@playwright/test";

import { AUTH_FILES } from "../auth/auth-files.ts";

test.use({ storageState: AUTH_FILES.maker });

test("a maker can edit, change status, and delete a project", async ({
  page,
  browser,
}) => {
  const title = `Lifecycle project ${Date.now()}`;
  const editedTitle = `${title} updated`;
  const description = "A description saved during the lifecycle test.";

  await page.goto("/create-project");
  await page.getByLabel(/Project title/).fill(title);
  await page.getByLabel(/Summary/).fill("A project for the lifecycle test");
  await page.getByLabel(/Description/).fill("Initial description.");
  await page.getByRole("combobox", { name: "Search categories" }).click();
  await page.getByRole("option", { name: "Woodworking" }).click();
  await page.getByRole("button", { name: "Publish", exact: true }).click();

  await expect(page).toHaveURL(/\/view-project\?projectId=/);
  await expect(page.getByRole("heading", { name: title })).toBeVisible();
  const projectUrl = page.url();

  await page.getByRole("link", { name: "Edit project" }).click();
  await page.getByLabel(/Project title/).fill(editedTitle);
  await page.getByLabel(/Description/).fill(description);
  await page.getByRole("button", { name: "Save & close" }).click();

  await expect(page).toHaveURL(/\/view-project\?projectId=/);
  await expect(page.getByRole("heading", { name: editedTitle })).toBeVisible();
  await expect(page.getByText(description, { exact: true })).toBeVisible();

  await page.getByRole("button", { name: "Active", exact: true }).click();
  let statusDialog = page.getByRole("dialog");
  await statusDialog.getByRole("button", { name: /Completed/ }).click();
  await statusDialog.getByRole("button", { name: "Update" }).click();
  await expect(
    page.getByRole("button", { name: "Completed", exact: true }),
  ).toBeVisible();

  await page.reload();
  await expect(page.getByRole("heading", { name: editedTitle })).toBeVisible();
  await expect(page.getByText(description, { exact: true })).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Completed", exact: true }),
  ).toBeVisible();

  const guestContext = await browser.newContext({
    storageState: AUTH_FILES.guest,
  });
  const guestPage = await guestContext.newPage();
  await guestPage.goto(projectUrl);
  await expect(guestPage.getByRole("heading", { name: editedTitle })).toBeVisible();
  await expect(guestPage.getByText("Completed", { exact: true })).toBeVisible();
  await expect(
    guestPage.getByRole("link", { name: "Edit project" }),
  ).toHaveCount(0);

  await page.getByRole("button", { name: "Completed", exact: true }).click();
  statusDialog = page.getByRole("dialog");
  await statusDialog.getByRole("button", { name: /Archived/ }).click();
  await statusDialog.getByRole("button", { name: "Update" }).click();
  await expect(
    page.getByRole("heading", { name: "Archive this project?" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Archive project" }).click();
  await expect(
    page.getByRole("button", { name: "Archived", exact: true }),
  ).toBeVisible();
  await guestPage.goto(projectUrl);
  await expect(guestPage.getByRole("alert")).toContainText(
    "This project was not found or you do not have access to it.",
  );

  await page.reload();
  await page.getByRole("button", { name: "Archived", exact: true }).click();
  statusDialog = page.getByRole("dialog");
  await expect(statusDialog.getByText("Restore Project", { exact: true })).toBeVisible();
  await statusDialog.getByRole("button", { name: "Restore" }).click();
  await expect(
    page.getByRole("button", { name: "Completed", exact: true }),
  ).toBeVisible();
  await page.reload();
  await expect(
    page.getByRole("button", { name: "Completed", exact: true }),
  ).toBeVisible();
  await guestPage.goto(projectUrl);
  await expect(guestPage.getByRole("heading", { name: editedTitle })).toBeVisible();
  await expect(guestPage.getByText("Completed", { exact: true })).toBeVisible();

  await page.getByRole("button", { name: "Completed", exact: true }).click();
  statusDialog = page.getByRole("dialog");
  await statusDialog.getByRole("button", { name: /Active/ }).click();
  await statusDialog.getByRole("button", { name: "Update" }).click();
  await expect(
    page.getByRole("button", { name: "Active", exact: true }),
  ).toBeVisible();

  await page.getByRole("button", { name: "Active", exact: true }).click();
  statusDialog = page.getByRole("dialog");
  await statusDialog.getByRole("button", { name: /Archived/ }).click();
  await statusDialog.getByRole("button", { name: "Update" }).click();
  await expect(
    page.getByRole("heading", { name: "Archive this project?" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Archive project" }).click();
  await expect(
    page.getByRole("button", { name: "Archived", exact: true }),
  ).toBeVisible();
  await guestPage.goto(projectUrl);
  await expect(guestPage.getByRole("alert")).toContainText(
    "This project was not found or you do not have access to it.",
  );

  await page.reload();
  await page.getByRole("button", { name: "Archived", exact: true }).click();
  statusDialog = page.getByRole("dialog");
  await expect(statusDialog.getByText("Restore Project", { exact: true })).toBeVisible();
  await statusDialog.getByRole("button", { name: "Restore" }).click();
  await expect(
    page.getByRole("button", { name: "Active", exact: true }),
  ).toBeVisible();
  await page.reload();
  await expect(
    page.getByRole("button", { name: "Active", exact: true }),
  ).toBeVisible();
  await guestPage.goto(projectUrl);
  await expect(guestPage.getByRole("heading", { name: editedTitle })).toBeVisible();
  await expect(guestPage.getByText("Active", { exact: true })).toBeVisible();

  await page.getByRole("button", { name: "Delete project" }).click();
  await expect(
    page.getByRole("heading", { name: "Delete project" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Cancel", exact: true }).click();
  await expect(page.getByRole("heading", { name: editedTitle })).toBeVisible();

  await page.getByRole("button", { name: "Delete project" }).click();
  await page.getByLabel("Name of project").fill(`${editedTitle} wrong`);
  await expect(page.getByRole("button", { name: "Confirm" })).toBeDisabled();
  await page.getByLabel("Name of project").fill(editedTitle);
  await page.getByRole("button", { name: "Confirm" }).click();

  await expect(page).toHaveURL(/\/projects$/);
  await guestPage.goto(projectUrl);
  await expect(guestPage.getByRole("alert")).toContainText(
    "This project was not found or you do not have access to it.",
  );
  await expect(guestPage.getByRole("heading", { name: editedTitle })).toHaveCount(0);
  await guestContext.close();
});
