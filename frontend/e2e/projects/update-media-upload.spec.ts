// AI declaration: 50% or more AI-generated
// Uploads a real file end to end: signed PUT to storage, verification, image
// processing, then display. In CI the backend stores uploads on disk
// (STORAGE_BACKEND=local) instead of R2.
import { expect, signIn, test, uniqueName, uploadFile } from "../fixtures.ts";

test("an image and video attached to an update upload and display", async ({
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
  const fileInput = attachments.locator('input[type="file"]');
  await uploadFile(page, fileInput, "sample.png");
  await uploadFile(page, fileInput, "sample.mp4");
  // Counted once the file is stored, verified and processed.
  await expect(attachments.getByLabel("2 attachments")).toBeVisible({ timeout: 30_000 });

  await page.getByRole("button", { name: "Post update", exact: true }).click();
  await expect(page).toHaveURL(/\/view-project\?projectId=/);

  const update = page.getByRole("article", { name: title });
  const picture = update
    .getByRole("list", { name: "Update pictures" })
    .getByRole("img", { name: "sample.png" });
  await expect(picture).toBeVisible();
  // Visible isn't enough: a broken link still shows an empty <img>, with a
  // naturalWidth of 0. sample.png is 64px wide.
  await expect(picture).toHaveJSProperty("naturalWidth", 64);

  const video = update.locator('video[aria-label="sample.mp4"]');
  await expect(video).toBeVisible();
  await expect
    .poll(() =>
      video.evaluate((element) =>
        "readyState" in element ? Number(element.readyState) : 0,
      ),
    )
    .toBeGreaterThan(0);
});
