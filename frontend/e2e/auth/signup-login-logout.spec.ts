// AI declaration: Below 50% AI-generated
// Sign up, log in, log out and log back in through the UI

import type { Page } from "@playwright/test";

import { expect, TEST_PASSWORD as PASSWORD, test, uniqueName } from "../fixtures.ts";

async function register(page: Page, username: string, email: string) {
  await page.goto("/register");
  await page.getByPlaceholder("Enter a username").fill(username);
  await page.getByPlaceholder("Enter your email address").fill(email);
  await page.getByPlaceholder("Enter a password").fill(PASSWORD);
  await page.getByPlaceholder("Confirm your password").fill(PASSWORD);
  await page.getByRole("button", { name: "Register" }).click();
}

async function logIn(page: Page, login: string) {
  await page.getByLabel("Email or username").fill(login);
  await page.getByPlaceholder("Enter your password").fill(PASSWORD);
  await page.getByRole("button", { name: "Log in" }).click();
  await expect(page.getByRole("button", { name: "Open profile menu" })).toBeVisible();
  await expect(page).not.toHaveURL(/\/login/);
}

async function logOut(page: Page) {
  await page.getByRole("button", { name: "Open profile menu" }).click();
  await page.getByRole("menuitem", { name: "Log out" }).click();
  await expect(page).toHaveURL(/\/login/);
  await expect(page.getByRole("button", { name: "Open profile menu" })).toHaveCount(0);
}

test("new user signs up, logs in, logs out and logs back in", async ({ page }) => {
  const username = uniqueName("signup");

  await register(page, username, `${username}@example.com`);
  await expect(page.getByRole("status")).toContainText("Account created");
  await page.getByRole("link", { name: "Go to login now" }).click();
  await expect(page).toHaveURL(/\/login/);

  await logIn(page, username);
  await logOut(page);
  await logIn(page, `${username}@example.com`);
});

test.describe("duplicate account", () => {
  // makerUser already exists in the db before the form is sent
  test("email already in use", async ({ page, makerUser }) => {
    await register(page, uniqueName("signup"), makerUser.email);
    await expect(page.getByRole("alert")).toHaveText("Email is already in use.");
    await expect(page).toHaveURL(/\/register/);
  });

  test("username already in use", async ({ page, makerUser }) => {
    await register(page, makerUser.username, `${uniqueName("signup")}@example.com`);
    await expect(page.getByRole("alert")).toHaveText("Username is already in use.");
    await expect(page).toHaveURL(/\/register/);
  });
});