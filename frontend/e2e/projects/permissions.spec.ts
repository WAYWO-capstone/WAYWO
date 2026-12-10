// AI declaration: 50% or more AI-generated
import type { APIRequestContext } from "@playwright/test";

import { expect, signIn, test, uniqueName } from "../fixtures.ts";

async function createUpdate(
  request: APIRequestContext,
  projectId: string,
  accessToken: string,
  title: string,
) {
  const response = await request.post(`/api/projects/${projectId}/updates`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    data: {
      title,
      body: "Documented by the project owner.",
      type: "PROGRESS",
      references: [],
    },
  });
  await expect(response).toBeOK();

  const update: { id: string; title: string; public: boolean } =
    await response.json();
  expect(update.public).toBe(true);
  return update;
}

test("guests can view published projects but have no project actions @permission", async ({
  page,
  guest,
  request,
  makerUser,
  createProject,
}) => {
  const project = await createProject({ publish: true });
  const secondProject = await createProject({ publish: true });
  const updateTitle = uniqueName("Public update");
  await createUpdate(request, project.id, makerUser.accessToken, updateTitle);

  await signIn(page, makerUser);
  await page.goto("/projects");
  await expect(
    page.getByRole("link", { name: `View full project: ${project.title}` }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: `View full project: ${secondProject.title}` }),
  ).toBeVisible();

  await guest.goto("/projects");
  await expect(
    guest.getByRole("heading", { name: "Projects", exact: true }),
  ).toBeVisible();
  await expect(guest.getByRole("alert")).toContainText(
    "Sign in to view your projects.",
  );
  await expect(
    guest.getByRole("link", { name: "Create project" }),
  ).toHaveCount(0);

  await guest.goto(`/view-project?projectId=${project.id}`);
  await expect(guest.getByRole("heading", { name: project.title })).toBeVisible();
  await expect(guest.getByRole("heading", { name: updateTitle })).toBeVisible();
  await expect(
    guest.getByRole("link", { name: "Edit project" }),
  ).toHaveCount(0);
  await expect(
    guest.getByRole("button", { name: "Delete project" }),
  ).toHaveCount(0);
  await expect(guest.getByRole("link", { name: "Add update" })).toHaveCount(0);

  const update = guest.getByRole("article", { name: updateTitle });
  await expect(update).toBeVisible();
  await expect(update.getByRole("link", { name: `Edit ${updateTitle}` })).toHaveCount(0);
  await expect(update.getByRole("button", { name: "Delete" })).toHaveCount(0);

  await guest.goto(`/view-project?projectId=${secondProject.id}`);
  await expect(
    guest.getByRole("heading", { name: secondProject.title }),
  ).toBeVisible();
});

test("another maker cannot edit or delete a project or its updates @permission", async ({
  page,
  request,
  makerUser,
  otherMaker,
  createProject,
}) => {
  const project = await createProject({ publish: true });
  const updateTitle = uniqueName("Owner update");
  const update = await createUpdate(
    request,
    project.id,
    makerUser.accessToken,
    updateTitle,
  );
  const otherHeaders = {
    Authorization: `Bearer ${otherMaker.accessToken}`,
  };
  const ownerHeaders = {
    Authorization: `Bearer ${makerUser.accessToken}`,
  };

  const projectEdit = await request.patch(`/api/projects/${project.id}`, {
    headers: otherHeaders,
    data: { title: "Unauthorized project edit" },
  });
  const updateEdit = await request.patch(
    `/api/projects/${project.id}/updates/${update.id}`,
    {
      headers: otherHeaders,
      data: { title: "Unauthorized update edit" },
    },
  );
  const updateDelete = await request.delete(
    `/api/projects/${project.id}/updates/${update.id}`,
    { headers: otherHeaders },
  );
  const projectDelete = await request.delete(`/api/projects/${project.id}`, {
    headers: otherHeaders,
  });

  expect(projectEdit.status()).toBe(403);
  expect(updateEdit.status()).toBe(403);
  expect(updateDelete.status()).toBe(403);
  expect(projectDelete.status()).toBe(403);

  const projectAfter = await request.get(`/api/projects/${project.id}`, {
    headers: ownerHeaders,
  });
  await expect(projectAfter).toBeOK();
  expect((await projectAfter.json()).title).toBe(project.title);

  const historyAfter = await request.get(
    `/api/projects/${project.id}/updates`,
    { headers: ownerHeaders },
  );
  await expect(historyAfter).toBeOK();
  expect((await historyAfter.json()).items).toContainEqual(
    expect.objectContaining({ id: update.id, title: updateTitle }),
  );

  await signIn(page, otherMaker);
  await page.goto(`/view-project?projectId=${project.id}`);
  await expect(page.getByRole("heading", { name: project.title })).toBeVisible();
  await expect(page.getByRole("heading", { name: updateTitle })).toBeVisible();
  await expect(page.getByRole("link", { name: "Edit project" })).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Delete project" })).toHaveCount(0);
  await expect(page.getByRole("link", { name: "Add update" })).toHaveCount(0);

  const updateArticle = page.getByRole("article", { name: updateTitle });
  await expect(updateArticle).toBeVisible();
  await expect(
    updateArticle.getByRole("link", { name: `Edit ${updateTitle}` }),
  ).toHaveCount(0);
  await expect(updateArticle.getByRole("button", { name: "Delete" })).toHaveCount(0);

  await page.goto(`/edit-project?projectId=${project.id}`);
  await expect(page.getByRole("alert")).toHaveText(
    "You can only edit your own projects.",
  );
  await expect(page.getByRole("textbox", { name: /Project title/ })).toHaveCount(
    0,
  );

  await page.goto(
    `/edit-update?projectId=${project.id}&updateId=${update.id}`,
  );
  await expect(page.getByRole("alert")).toHaveText(
    "You can only edit your own updates.",
  );
  await expect(page.getByRole("textbox", { name: /Update title/ })).toHaveCount(
    0,
  );
});
