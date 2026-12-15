// AI declaration: 50% or more AI-generated
// Verifies unsupported and oversized files are rejected before update upload.
import { expect, signIn, test, uploadFile } from "../fixtures.ts";

test("unsupported and oversized update attachments show errors", async ({
  page,
  makerUser,
  createProject,
}) => {
  const project = await createProject({ publish: true });
  await signIn(page, makerUser);

  await page.goto(`/add-update?projectId=${project.id}`);
  const attachments = page.locator("section", {
    has: page.getByRole("heading", { name: "Attachments" }),
  });
  const fileInput = attachments.locator('input[type="file"]');
  await expect(fileInput).toBeEnabled({ timeout: 30_000 });

  await uploadFile(page, fileInput, "disallowed.html");
  await expect(
    attachments.getByText("disallowed.html isn't a supported file type."),
  ).toBeVisible();
  await expect(attachments.getByText("disallowed.html", { exact: true })).toHaveCount(0);
  await expect(attachments.getByLabel(/^\d+ attachments?$/)).toHaveCount(0);

  await uploadFile(page, fileInput, "oversized.jpg");
  await expect(
    attachments.getByText("oversized.jpg is larger than 50 MB."),
  ).toBeVisible();
  await expect(attachments.getByText("oversized.jpg", { exact: true })).toHaveCount(0);
  await expect(attachments.getByLabel(/^\d+ attachments?$/)).toHaveCount(0);
});
