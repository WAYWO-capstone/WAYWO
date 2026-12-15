// AI declaration: 50% or more AI-generated
// Uploads a file to a project's resources end to end (#129).
import { expect, signIn, test, uploadFile } from "../fixtures.ts";

// e2e/files/sample.pdf is 592 bytes. 
// Sizes under 1 KB are shown in bytes.
const PDF_SIZE = "592 B";

test("an uploaded PDF appears in the project's resources with its name and size", async ({
  page,
  makerUser,
  createProject,
}) => {
  const project = await createProject({ publish: true });
  await signIn(page, makerUser);
  await page.goto(`/view-project?projectId=${project.id}`);

  const resources = page.getByRole("region", { name: "Project resources" });
  await resources.getByRole("button", { name: "Add file" }).click();
  await uploadFile(page, resources.locator('input[type="file"]'), "sample.pdf");

  // Listed once the file is stored, verified and attached to the project.
  const file = resources
    .getByRole("list", { name: "Saved files" })
    .getByRole("listitem")
    .filter({ hasText: "sample.pdf" });
  await expect(file).toBeVisible();
  await expect(file).toContainText(PDF_SIZE);

  // Ensure it has been saved on the server.
  await page.reload();
  await expect(file).toBeVisible();
  await expect(file).toContainText(PDF_SIZE);
});
