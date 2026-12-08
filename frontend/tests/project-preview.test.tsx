// AI declaration: No substantial AI-generated code
// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import type { ComponentProps } from "react";
import { afterEach, expect, test, vi } from "vitest";
import type { ProjectView } from "../src/api/models";
import { ProjectPreview } from "../src/components/projects/ProjectPreview";

const DRAFT: ProjectView = {
  id: "draft-1",
  author_id: "maker-1",
  author: { username: "maker", profile_picture_link: null },
  title: "Saved title",
  summary: "Saved summary",
  description: "Built from reclaimed oak.",
  category: { id: "woodworking", name: "Woodworking", description: "" },
  tags: [],
  status: "DRAFT",
  public: false,
  is_owner: true,
  created_at: "2026-11-28T12:00:00Z",
  last_autosaved_at: null,
  published_at: null,
  completed_at: null,
  archived_at: null,
};

const FIELDS = {
  title: "Oak stool",
  summary: "A small stool for the workshop.",
  description: DRAFT.description,
  category_id: DRAFT.category.id,
  tags: [],
};

type PublishForm = ComponentProps<typeof ProjectPreview>["publishForm"];

function renderPreview(overrides: Partial<PublishForm> = {}) {
  const onBackToEditing = vi.fn();
  const onFormSubmit = vi.fn();
  const publishForm: PublishForm = {
    id: "draft-form",
    fields: FIELDS,
    canPublish: true,
    disabled: false,
    isPublishing: false,
    error: "",
    ...overrides,
  };

  render(
    <QueryClientProvider client={new QueryClient()}>
      <form
        id={publishForm.id}
        onSubmit={(event) => {
          event.preventDefault();
          onFormSubmit((event.submitter as HTMLButtonElement | null)?.value);
        }}
      />
      <ProjectPreview
        project={DRAFT}
        onBackToEditing={onBackToEditing}
        publishForm={publishForm}
      />
    </QueryClientProvider>,
  );

  return { onBackToEditing, onFormSubmit };
}

afterEach(cleanup);

test("shows the current title and summary in the preview", () => {
  renderPreview();

  expect(screen.getByRole("heading", { name: FIELDS.title })).toBeTruthy();
  expect(screen.getByText(FIELDS.summary)).toBeTruthy();
});

test("shows placeholders and disables Publish for an incomplete draft", () => {
  renderPreview({
    fields: { ...FIELDS, title: "   ", summary: "" },
    canPublish: false,
  });

  expect(screen.getByRole("heading", { name: "[Project title]" })).toBeTruthy();
  expect(screen.getByText("[Summary]")).toBeTruthy();
  expect(screen.getByRole("button", { name: "Publish" }))
    .toHaveProperty("disabled", true);
});

test.each(["Close", "Back to editing"])("%s returns to the editor", (name) => {
  const { onBackToEditing, onFormSubmit } = renderPreview();

  fireEvent.click(screen.getByRole("button", { name }));

  expect(onBackToEditing).toHaveBeenCalledTimes(1);
  expect(onFormSubmit).not.toHaveBeenCalled();
});

test("Publish sends the publish intent to the linked form", () => {
  const { onFormSubmit } = renderPreview();

  fireEvent.click(screen.getByRole("button", { name: "Publish" }));

  expect(onFormSubmit).toHaveBeenCalledTimes(1);
  expect(onFormSubmit).toHaveBeenCalledWith("publish");
});
