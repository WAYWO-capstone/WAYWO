// AI declaration: 50% or more AI-generated
import { expect, signIn, test, uniqueName, uploadFile } from "../fixtures.ts";

test("an image and video attached to an update display on the project", async ({
  page,
  makerUser,
  createProject,
}) => {
  const project = await createProject({ publish: true });
  const title = uniqueName("Documented progress");
  await signIn(page, makerUser);

  await page.goto(`/add-update?projectId=${project.id}`);
  await page.getByLabel(/Update title/).fill(title);
  await page.getByRole("group", { name: /Update type/ }).getByText("Progress", { exact: true }).click();
  await page.getByLabel(/Detailed content/).fill("Added a progress image and video.");

  const attachments = page.locator("section", {
    has: page.getByRole("heading", { name: "Attachments" }),
  });
  const fileInput = attachments.locator('input[type="file"]');
  await uploadFile(page, fileInput, "sample.png");
  await uploadFile(page, fileInput, "sample.mp4");
  await expect(attachments.getByLabel("2 attachments")).toBeVisible({ timeout: 30_000 });

  await page.getByRole("button", { name: "Post update", exact: true }).click();
  await expect(page).toHaveURL(/\/view-project\?projectId=/);

  const update = page.getByRole("article", { name: title });
  const picture = update
    .getByRole("list", { name: "Update pictures" })
    .getByRole("img", { name: "sample.png" });
  await expect(picture).toBeVisible();
  await expect(picture).toHaveJSProperty("naturalWidth", 64);

  const video = update.locator('video[aria-label="sample.mp4"]');
  await expect(video).toBeVisible();
  await expect(video).toHaveAttribute("src", /.+/);
});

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

  await uploadFile(page, fileInput, "oversized.jpg");
  await expect(
    attachments.getByText("oversized.jpg is larger than 50 MB."),
  ).toBeVisible();
});
