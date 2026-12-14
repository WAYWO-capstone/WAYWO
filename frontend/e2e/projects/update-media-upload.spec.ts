// AI declaration: 50% or more AI-generated
// Uploads a real file end to end: signed PUT to storage, verification, image
// processing, then display. In CI the backend stores uploads on disk
// (STORAGE_BACKEND=local) instead of R2.
import { expect, signIn, test, uniqueName } from "../fixtures.ts";

// A 24x16 PNG: small, but a real image the backend can decode and resize.
const PICTURE = {
  name: "bracket.png",
  mimeType: "image/png",
  buffer: Buffer.from(
    "iVBORw0KGgoAAAANSUhEUgAAABgAAAAQCAIAAACDRijCAAAAHElEQVR42mPc4GXFQA3AxEAlMGrQqEGjBo1UgwDJKQFUCdstFgAAAABJRU5ErkJggg==",
    "base64",
  ),
};

test("a picture attached to an update uploads and displays", async ({
  page,
  makerUser,
  createProject,
}) => {
  const project = await createProject({ publish: true });
  const title = uniqueName("Printed the bracket");
  await signIn(page, makerUser);

  await page.goto(`/add-update?projectId=${project.id}`);
  await page.getByLabel(/Update title/).fill(title);
  await page.getByRole("group", { name: /Update type/ }).getByText("Progress", { exact: true }).click();
  await page.getByLabel(/Detailed content/).fill("First print of the motor bracket.");

  const attachments = page.locator("section", {
    has: page.getByRole("heading", { name: "Attachments" }),
  });
  await attachments.locator('input[type="file"]').setInputFiles(PICTURE);
  // Counted once the file is stored, verified and processed.
  await expect(attachments.getByLabel("1 attachment")).toBeVisible({ timeout: 30_000 });

  await page.getByRole("button", { name: "Post update", exact: true }).click();
  await expect(page).toHaveURL(/\/view-project\?projectId=/);

  const picture = page
    .getByRole("article", { name: title })
    .getByRole("list", { name: "Update pictures" })
    .getByRole("img", { name: PICTURE.name });
  await expect(picture).toBeVisible();
  // Visible isn't enough: a broken link still shows an empty <img>, with a
  // naturalWidth of 0. The 24px-wide picture is never enlarged when processed.
  await expect(picture).toHaveJSProperty("naturalWidth", 24);
});
