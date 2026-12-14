// AI declaration: 50% or more AI-generated
// Verifies the uploadFile helper with a committed disallowed file and a runtime-generated oversized file.

import { expect, signIn, test, uploadFile } from "./fixtures.ts";

test("uploadFile attaches committed and oversized test files to an upload input", async ({
  page,
  makerUser,
}) => {
  await signIn(page, makerUser);
  await page.goto("/profile");

  const fileInput = page.getByLabel("Choose profile picture");
  await expect(fileInput).toBeEnabled();

  // Exercise uploadFile with a Playwright Locator.
  await uploadFile(page, fileInput, "disallowed.html");
  await expect(page.getByText("Please choose an image file.")).toBeVisible();

  // Exercise uploadFile with a CSS selector string.
  await uploadFile(page, 'input[type="file"]', "oversized.jpg");
  await expect(
    page.getByText("Choose an image that is 5 MB or smaller."),
  ).toBeVisible();
});
