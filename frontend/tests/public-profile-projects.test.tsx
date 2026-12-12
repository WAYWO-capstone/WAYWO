// AI declaration: 50% or more AI-generated
// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, test, vi } from "vitest";
import type { ProjectResult } from "@/api/models";
import { PublicProfilePage } from "@/components/profile/PublicProfilePage";
import { toProfileProjects } from "@/lib/profiles";

vi.mock("@/lib/auth", () => ({
  useCurrentProfile: () => ({ data: undefined }),
}));

afterEach(cleanup);

const profile = {
  username: "ada",
  bio: null,
  pictureUrl: null,
};

function project(overrides: Partial<ProjectResult> = {}): ProjectResult {
  return {
    id: "project-1",
    author_id: "author-1",
    title: "Crochet tote",
    summary: "A sturdy bag",
    description: "The long write-up.",
    status: "ACTIVE",
    public: true,
    category: { id: "category-1", name: "Textiles", description: "" },
    tags: [],
    created_at: "2026-01-01T00:00:00Z",
    last_autosaved_at: null,
    published_at: "2026-02-01T00:00:00Z",
    completed_at: null,
    archived_at: null,
    ...overrides,
  };
}

describe("public profile projects", () => {
  test("turns published projects into cards and leaves drafts out", () => {
    const cards = toProfileProjects([
      project(),
      project({
        id: "project-2",
        title: "Draft lamp",
        status: "DRAFT",
        public: false,
        published_at: null,
      }),
      project({
        id: "project-3",
        title: "Finished quilt",
        status: "COMPLETED",
        published_at: "2026-03-01T00:00:00Z",
      }),
    ]);

    expect(cards.map((card) => card.title)).toEqual(["Crochet tote", "Finished quilt"]);
    expect(cards[0]).toMatchObject({
      description: "A sturdy bag",
      category: "Textiles",
      status: "active",
      createdAt: "2026-02-01T00:00:00Z",
      href: "/view-project?projectId=project-1",
      imageUrl: null,
    });
    expect(cards[1]?.status).toBe("completed");
  });

  test("shows the creator's projects and the count", () => {
    render(
      <PublicProfilePage profile={profile} projects={toProfileProjects([project()])} />,
    );

    expect(screen.getByRole("heading", { name: "Crochet tote" })).toBeTruthy();
    expect(screen.getByText("A sturdy bag")).toBeTruthy();
    expect(screen.getByText("projects").nextElementSibling?.textContent).toBe("1");
    expect(screen.queryByText("No projects yet")).toBeNull();
  });

  test("shows an empty state only after the list has loaded", () => {
    const { rerender } = render(
      <PublicProfilePage profile={profile} projectsPending />,
    );

    expect(screen.getByRole("status").textContent).toContain("Loading projects");
    expect(screen.queryByText("No projects yet")).toBeNull();

    rerender(<PublicProfilePage profile={profile} projects={[]} />);

    expect(screen.getByText("No projects yet")).toBeTruthy();
    expect(screen.getByText("projects").nextElementSibling?.textContent).toBe("0");
  });
});
