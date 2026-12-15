// AI declaration: 50% or more AI-generated
import { execFileSync } from "node:child_process";

import { expect, signIn, test, uniqueName } from "../fixtures.ts";

// The script writes to the local backend's database
test.skip(!!process.env.BASE_URL, "needs the local backend database");

// E2E runs can't upload to R2, so the file is added straight to the database
function addResource(projectId: string, title: string): string {
  return execFileSync("python", ["-m", "scripts.e2e_add_resource", projectId, title], {
    cwd: "../backend",
    encoding: "utf8",
  }).trim();
}

test("only the owner can edit a resource description, and everyone sees it @permission", async ({
  page,
  guest,
  request,
  makerUser,
  otherMaker,
  createProject,
}) => {
  const project = await createProject({ publish: true });
  const title = uniqueName("wiring.pdf");
  const resourceId = addResource(project.id, title);
  const description = "Wiring diagram for the motor driver.";

  // Owner edits the description
  await signIn(page, makerUser);
  await page.goto(`/view-project?projectId=${project.id}`);
  await page.getByRole("button", { name: `Actions for ${title}` }).click();
  await page.getByRole("menuitem", { name: "Edit description" }).click();
  const editor = page.getByLabel(`Description for ${title}`);
  await editor.fill(description);
  await page.getByRole("button", { name: "Save", exact: true }).click();
  // Wait for the save to finish before reloading
  // Waiting for the text isn't enough, because the open
  // editor already contains it.
  await expect(editor).toBeHidden();
  await expect(page.getByText(description)).toBeVisible();

  // Saved on the server, not only on screen
  await page.reload();
  await expect(page.getByText(description)).toBeVisible();

  // Another maker can't change it
  const rejected = await request.patch(
    `/api/projects/${project.id}/resources/${resourceId}`,
    {
      headers: { Authorization: `Bearer ${otherMaker.accessToken}` },
      data: { description: "Changed by someone else" },
    },
  );
  expect(rejected.status()).toBe(403);

  // A guest sees the unchanged description, without an actions menu or edit button
  await guest.goto(`/view-project?projectId=${project.id}`);
  await expect(guest.getByText(description)).toBeVisible();
  await expect(guest.getByRole("button", { name: `Actions for ${title}` })).toHaveCount(0);
  await expect(guest.getByRole("button", { name: /Edit description/ })).toHaveCount(0);
});
