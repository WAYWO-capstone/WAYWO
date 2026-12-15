// AI declaration: 50% or more AI-generated
import { expect, test, type Page } from "@playwright/test";

import { AUTH_FILES } from "../auth/auth-files.ts";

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

async function postUpdate(
  page: Page,
  title: string,
  body: string,
  type: "Progress" | "Problem" | "Solution" = "Progress",
  problemTitle?: string,
) {
  await page.getByRole("link", { name: "Add update" }).click();
  await page.getByLabel(/Update title/).fill(title);
  await page.getByRole("group", { name: /Update type/ }).getByText(type, { exact: true }).click();
  await page.getByLabel(/Detailed content/).fill(body);
  if (problemTitle) {
    await page.getByLabel("Search updates to link").click();
    await page.getByRole("option", { name: problemTitle }).click();
    await page.getByLabel("Relationship to ").selectOption("SOLVES");
  }
  await page.getByRole("button", { name: "Post update", exact: true }).click();
  await expect(page).toHaveURL(/\/view-project\?projectId=/);
}

test("two updates appear on that project only", async ({ page }) => {
  const project = `Shelf ${Date.now()}`;
  const otherProject = `Table ${Date.now()}`;
  const first = `Cut the boards ${Date.now()}`;
  const second = `Sanded the boards ${Date.now()}`;

  await publishProject(page, project);
  const projectUrl = page.url();
  await postUpdate(page, first, "Measured and cut the boards.");
  await postUpdate(page, second, "Sanded until the edges were smooth.");

  await expect(page.getByRole("heading", { name: first })).toBeVisible();
  await expect(page.getByRole("heading", { name: second })).toBeVisible();

  await publishProject(page, otherProject);
  await expect(page.getByText("No updates were found.", { exact: true })).toBeVisible();

  await page.goto(projectUrl);
  await expect(page.getByRole("heading", { name: first })).toBeVisible();
  await expect(page.getByRole("heading", { name: second })).toBeVisible();
});

test("newer updates are listed first and each shows a date", async ({ page }) => {
  const project = `Shelf ${Date.now()}`;
  const first = `Cut the boards ${Date.now()}`;
  const second = `Sanded the boards ${Date.now()}`;
  const year = String(new Date().getFullYear());

  await publishProject(page, project);
  await postUpdate(page, first, "Measured and cut the boards.");
  await postUpdate(page, second, "Sanded until the edges were smooth.");

  const titles = page.getByRole("region", { name: "Updates" }).getByRole("heading", { level: 3 });
  await expect(titles).toHaveText([second, first]);

  for (const title of [second, first]) {
    const posted = page.getByRole("article", { name: title }).getByRole("time");
    await expect(posted).toBeVisible();
    await expect(posted).toContainText("ago");
    await expect(posted).toHaveAttribute("title", new RegExp(year));
  }
});

test("empty required fields show validation errors", async ({ page }) => {
  await publishProject(page, `Shelf ${Date.now()}`);
  await page.getByRole("link", { name: "Add update" }).click();
  await page.getByRole("button", { name: "Post update", exact: true }).click();

  await expect(page).toHaveURL(/\/add-update\?projectId=/);
  await expect(page.getByText("Title needs at least 3 characters")).toBeVisible();
  await expect(page.getByText("Choose an update type")).toBeVisible();
  await expect(page.getByText("Add a description")).toBeVisible();
});

test("project updates show a problem and its linked solution", async ({ page }) => {
  const problem = "Shelf sagged";
  const solution = "Added a support";
  const problemBody = "The middle bowed under the weight of the books.";
  const solutionBody = "A center bracket kept the shelf level.";

  await publishProject(page, "Bookshelf");
  const projectUrl = page.url();
  await postUpdate(page, problem, problemBody, "Problem");
  await postUpdate(page, solution, solutionBody, "Solution", problem);

  await page.goto(projectUrl);
  const updates = page.getByRole("region", { name: "Updates" });
  const issue = updates.getByRole("article", { name: problem, exact: true });
  const fix = updates.getByRole("article", { name: solution, exact: true });
  await expect(issue.getByText("Problem", { exact: true })).toBeVisible();
  await expect(issue.getByText(problemBody)).toBeVisible();
  await expect(fix.getByText("Solution", { exact: true })).toBeVisible();
  await expect(fix.getByText(solutionBody)).toBeVisible();
  await expect(fix.getByRole("link", { name: "Solves Shelf sagged Problem", exact: true })).toBeVisible();
  await expect(fix.getByRole("link", { name: `Solves ${problem} Problem`, exact: true })).toBeVisible();
  await expect(issue.getByRole("link", { name: `Solved by ${solution} Solution`, exact: true })).toBeVisible();
});
