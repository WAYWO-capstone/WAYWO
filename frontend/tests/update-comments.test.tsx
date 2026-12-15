// AI declaration: 50% or more AI-generated
// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen, waitFor, act } from "@testing-library/react";
import type { ReactNode } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { ProjectStatus, ProjectUpdate, UpdateComment } from "@/api/models";
import { UpdateComments } from "@/components/projects/UpdateComments";
import { UpdateItem } from "@/components/projects/UpdateItem";

const auth = vi.hoisted(() => ({ isAuthenticated: true }));

vi.mock("@/lib/auth", () => ({
  useIsAuthenticated: () => auth.isAuthenticated,
  useCurrentProfile: () => ({
    data: { username: "Maya Chen", profile_picture_link: null },
  }),
}));

vi.mock("@tanstack/react-router", () => ({
  Link: ({
    children,
    to,
    search,
    ...props
  }: {
    children: ReactNode;
    to: string;
    search?: Record<string, string>;
  }) => (
    <a href={`${to}?${new URLSearchParams(search)}`} {...props}>
      {children}
    </a>
  ),
  useNavigate: () => vi.fn(),
}));

const UPDATE_ID = "update-1";
const PROJECT_ID = "project-1";

function makeUpdate(): ProjectUpdate {
  return {
    id: UPDATE_ID,
    project_id: PROJECT_ID,
    author_id: "project-maker",
    title: "Build progress",
    body: "Making progress",
    type: "PROGRESS",
    public: true,
    created_at: "2026-12-10T12:00:00Z",
    updated_at: "2026-12-10T12:00:00Z",
    author: { username: "maker-last", profile_picture_link: null },
  };
}

function makeComment(
  id: string,
  body: string,
  overrides: Partial<UpdateComment> = {},
): UpdateComment {
  return {
    id,
    update_id: UPDATE_ID,
    project_id: PROJECT_ID,
    author_id: `author-${id}`,
    body,
    created_at: "2026-12-10T12:00:00Z",
    is_mine: false,
    author: {
      id: `author-${id}`,
      username: `maker-${id}`,
      profile_picture_link: null,
    },
    responses: [],
    ...overrides,
  };
}

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status });
}

function renderComments(
  queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  }),
  isOpen = true,
  projectStatus: ProjectStatus = "ACTIVE",
) {
  return render(
    <QueryClientProvider client={queryClient}>
      <UpdateComments
        updateId={UPDATE_ID}
        projectId={PROJECT_ID}
        updateTitle="Build progress"
        projectMakerUsername="maker-last"
        projectStatus={projectStatus}
        isOpen={isOpen}
        onCommentCountChange={vi.fn()}
      />
    </QueryClientProvider>,
  );
}

let fetchMock: ReturnType<typeof vi.fn>;
let comments: UpdateComment[];

beforeEach(() => {
  auth.isAuthenticated = true;
  comments = [];
  fetchMock = vi.fn(async (request: Request) => {
    if (request.method === "GET") return json(comments);
    if (request.method === "POST") {
      const { body } = (await request.clone().json()) as { body: string };
      return json(
        makeComment("new", body, {
          is_mine: true,
          author: {
            id: "current-user",
            username: "current-maker",
            profile_picture_link: null,
          },
        }),
        201,
      );
    }
    return json({}, 404);
  });
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("update comments", () => {
  test("renders comments in API order with author, date, and the own-comment marker", async () => {
    comments = [
      makeComment("first", "First comment", {
        created_at: "2026-12-09T12:00:00Z",
        responses: [
          makeComment("reply", "Thanks for the details.", {
            author: {
              id: "reply-author",
              username: "Maya Chen",
              profile_picture_link: null,
            },
          }),
        ],
      }),
      makeComment("mine", "My comment", {
        is_mine: true,
        author: {
          id: "current-user",
          username: "current-maker",
          profile_picture_link: null,
        },
      }),
      makeComment("last", "Last comment", {
        created_at: "2026-12-11T12:00:00Z",
      }),
    ];

    renderComments();

    await screen.findByText("Last comment");
    const text = document.body.textContent ?? "";
    expect(text.indexOf("First comment")).toBeLessThan(text.indexOf("My comment"));
    expect(text.indexOf("My comment")).toBeLessThan(text.indexOf("Last comment"));
    expect(screen.getByText("current-maker")).toBeTruthy();
    expect(screen.getByText("You")).toBeTruthy();
    expect(screen.getByText("Maker")).toBeTruthy();
    expect(screen.getByText("Thanks for the details.")).toBeTruthy();
    expect(screen.getAllByRole("time").length).toBe(4);
    expect(
      screen.getByText("First comment").parentElement?.querySelector("time")?.getAttribute("dateTime"),
    ).toBe("2026-12-09T12:00:00Z");
  });

  test("shows guests the login and registration prompt with a return path", async () => {
    auth.isAuthenticated = false;
    renderComments();

    expect(await screen.findByText("No comments yet")).toBeTruthy();
    expect(screen.queryByRole("textbox", { name: "Write a comment" })).toBeNull();
    expect(screen.getByRole("link", { name: "Log in" }).getAttribute("href")).toContain(
      "/login?redirect=%2Fview-project%3FprojectId%3Dproject-1%26updateId%3Dupdate-1",
    );
    expect(screen.getByRole("link", { name: "Sign up" }).getAttribute("href")).toContain(
      "/register?redirect=%2Fview-project%3FprojectId%3Dproject-1%26updateId%3Dupdate-1",
    );
  });

  test("explains that draft projects cannot receive comments", async () => {
    renderComments(undefined, true, "DRAFT");

    expect(
      await screen.findByText(
        "Comments are unavailable because this project is a draft. Publish it to let people comment.",
      ),
    ).toBeTruthy();
    expect(screen.queryByRole("textbox", { name: "Write a comment" })).toBeNull();
    expect(fetchMock.mock.calls.map(([request]) => (request as Request).method)).toEqual([
      "GET",
    ]);
  });

  test("toggles the comments thread and shows the count including replies", async () => {
    comments = [
      makeComment("first", "First comment", {
        responses: [makeComment("reply", "A reply")],
      }),
      makeComment("second", "Second comment"),
    ];
    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
    render(
      <QueryClientProvider client={queryClient}>
        <UpdateItem update={makeUpdate()} commentsEnabled />
      </QueryClientProvider>,
    );

    const toggle = screen.getByRole("button", {
      name: "Show comments on Build progress",
    });
    expect(toggle.getAttribute("aria-expanded")).toBe("false");
    expect(await screen.findByText("Comments (3)")).toBeTruthy();
    expect(toggle.getAttribute("aria-label")).toBe(
      "Show comments on Build progress, 3 comments",
    );
    expect(screen.queryByRole("region", { name: "Comments for Build progress" })).toBeNull();

    fireEvent.click(toggle);
    expect(toggle.getAttribute("aria-expanded")).toBe("true");
    expect(toggle.getAttribute("aria-label")).toBe(
      "Hide comments on Build progress, 3 comments",
    );
    expect(await screen.findByText("First comment")).toBeTruthy();
    expect(screen.getByText("A reply")).toBeTruthy();

    fireEvent.click(toggle);
    expect(toggle.getAttribute("aria-expanded")).toBe("false");
    expect(screen.queryByRole("region", { name: "Comments for Build progress" })).toBeNull();
  });

  test("posts a comment and adds it to the thread without reloading", async () => {
    renderComments();
    const originalPath = window.location.pathname;
    const textbox = await screen.findByRole("textbox", { name: "Write a comment" });
    fireEvent.change(textbox, { target: { value: "  A useful note  " } });
    fireEvent.click(screen.getByRole("button", { name: "Post comment" }));

    expect(await screen.findByText("A useful note")).toBeTruthy();
    expect(fetchMock.mock.calls.map(([request]) => (request as Request).method)).toEqual([
      "GET",
      "POST",
    ]);
    const post = fetchMock.mock.calls
      .map(([request]) => request as Request)
      .find((request) => request.method === "POST");
    expect(post).toBeTruthy();
    expect(await post!.clone().json()).toEqual({ body: "A useful note" });
    expect(textbox).toHaveProperty("value", "");
    expect(screen.getByText("You")).toBeTruthy();
    expect(window.location.pathname).toBe(originalPath);
  });

  test("refetches the full thread after posting when the original load failed", async () => {
    let getCount = 0;
    const existing = makeComment("existing", "Existing comment");
    const created = makeComment("created", "Posted comment", {
      is_mine: true,
      author: {
        id: "current-user",
        username: "current-maker",
        profile_picture_link: null,
      },
    });
    fetchMock.mockImplementation(async (request: Request) => {
      if (request.method === "GET") {
        getCount += 1;
        if (getCount === 1) return json({ detail: "Unavailable" }, 500);
        return json([existing, created]);
      }
      if (request.method === "POST") return json(created, 201);
      return json({}, 404);
    });
    renderComments();
    expect(await screen.findByText("We couldn't load comments")).toBeTruthy();

    fireEvent.change(screen.getByRole("textbox", { name: "Write a comment" }), {
      target: { value: "Posted comment" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Post comment" }));

    expect(await screen.findByText("Existing comment")).toBeTruthy();
    expect(screen.getByText("Posted comment")).toBeTruthy();
    expect(getCount).toBe(2);
  });

  test("keeps the typed comment and shows API errors", async () => {
    fetchMock.mockImplementation(async (request: Request) => {
      if (request.method === "GET") return json([]);
      return json({ detail: "Comment body cannot exceed 2000 characters" }, 400);
    });
    renderComments();
    const textbox = await screen.findByRole("textbox", { name: "Write a comment" });
    fireEvent.change(textbox, { target: { value: "Please keep this draft" } });
    fireEvent.click(screen.getByRole("button", { name: "Post comment" }));

    expect(
      await screen.findByText("Comment body cannot exceed 2000 characters"),
    ).toBeTruthy();
    expect(textbox).toHaveProperty("value", "Please keep this draft");
    expect(screen.getByRole("button", { name: "Try again" })).toBeTruthy();

    fireEvent.change(textbox, { target: { value: "Edited draft" } });
    expect(
      screen.queryByText("Comment body cannot exceed 2000 characters"),
    ).toBeNull();
    expect(screen.getByRole("button", { name: "Post comment" })).toBeTruthy();
  });

  test("shows the character limit error and disables oversized comments", async () => {
    renderComments();
    const textbox = await screen.findByRole("textbox", { name: "Write a comment" });
    fireEvent.change(textbox, { target: { value: "x".repeat(2013) } });

    expect(screen.getByText("2,013/2,000")).toBeTruthy();
    expect(
      screen.getByText("Comments can be up to 2,000 characters. Remove 13 to post."),
    ).toBeTruthy();
    expect(screen.getByRole("button", { name: "Post comment" })).toHaveProperty(
      "disabled",
      true,
    );
  });

  test("counts the trimmed comment in Unicode code points", async () => {
    renderComments();
    const textbox = await screen.findByRole("textbox", { name: "Write a comment" });
    const commentBody = "😀".repeat(1001);
    fireEvent.change(textbox, {
      target: { value: `  ${commentBody}  ` },
    });

    expect(screen.getByText("1,001/2,000")).toBeTruthy();
    const submit = screen.getByRole("button", { name: "Post comment" });
    expect(submit).toHaveProperty("disabled", false);
    fireEvent.click(submit);

    await waitFor(() =>
      expect(
        fetchMock.mock.calls.some(
          ([request]) => (request as Request).method === "POST",
        ),
      ).toBe(true),
    );
    const post = fetchMock.mock.calls
      .map(([request]) => request as Request)
      .find((request) => request.method === "POST");
    expect(await post!.clone().json()).toEqual({ body: commentBody });
  });

  test("disables submit while the create request is in progress", async () => {
    let finishPost: ((response: Response) => void) | undefined;
    fetchMock.mockImplementation((request: Request) => {
      if (request.method === "GET") return Promise.resolve(json([]));
      return new Promise((resolve) => {
        finishPost = resolve;
      });
    });
    renderComments();
    const textbox = await screen.findByRole("textbox", { name: "Write a comment" });
    fireEvent.change(textbox, { target: { value: "Posting now" } });
    const submit = screen.getByRole("button", { name: "Post comment" });
    fireEvent.click(submit);
    const postingButton = await screen.findByRole("button", { name: "Posting..." });
    expect(postingButton).toHaveProperty("disabled", true);

    await act(async () => {
      finishPost?.(
        json(
          makeComment("pending", "Posting now", {
            is_mine: true,
          }),
          201,
        ),
      );
    });
    expect(await screen.findByText("Posting now")).toBeTruthy();
    await waitFor(() =>
      expect(screen.getByRole("button", { name: "Post comment" })).toHaveProperty(
        "disabled",
        true,
      ),
    );
  });

  test("shows loading, retryable load errors, and the empty state", async () => {
    let finishLoad: ((response: Response) => void) | undefined;
    fetchMock.mockImplementationOnce(
      () =>
        new Promise((resolve) => {
          finishLoad = resolve;
        }),
    );
    renderComments();
    expect(screen.getByRole("status").textContent).toContain("Loading comments");

    await act(async () => {
      finishLoad?.(json({ detail: "Unavailable" }, 500));
    });
    expect(await screen.findByRole("alert")).toBeTruthy();
    expect(
      screen.getByText("The server returned HTTP 500. Try again."),
    ).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(await screen.findByText("No comments yet")).toBeTruthy();
  });

  test("keeps cached comments visible when a background refresh fails", async () => {
    const existing = makeComment("existing", "Previously loaded comment");
    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
    queryClient.setQueryData(["update-comments", UPDATE_ID], [existing]);
    fetchMock.mockImplementation(async () => json({ detail: "Unavailable" }, 500));

    renderComments(queryClient);

    expect(await screen.findByText("Previously loaded comment")).toBeTruthy();
    expect(
      await screen.findByText(
        "We couldn't refresh comments. Showing previously loaded comments.",
      ),
    ).toBeTruthy();
    expect(screen.getByRole("button", { name: "Try again" })).toBeTruthy();
  });

  test("keeps a posted comment when an in-flight refresh resolves afterward", async () => {
    const existing = makeComment("existing", "Existing comment");
    const created = makeComment("new", "Posted comment", {
      is_mine: true,
      author: {
        id: "current-user",
        username: "current-maker",
        profile_picture_link: null,
      },
    });
    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
    queryClient.setQueryData(["update-comments", UPDATE_ID], [existing]);
    let finishLoad: ((response: Response) => void) | undefined;
    fetchMock.mockImplementation((request: Request) => {
      if (request.method === "GET") {
        return new Promise((resolve) => {
          finishLoad = resolve;
        });
      }
      if (request.method === "POST") return Promise.resolve(json(created, 201));
      return Promise.resolve(json({}, 404));
    });

    renderComments(queryClient);
    expect(await screen.findByText("Existing comment")).toBeTruthy();
    await waitFor(() =>
      expect(
        fetchMock.mock.calls.some(
          ([request]) => (request as Request).method === "GET",
        ),
      ).toBe(true),
    );
    fireEvent.change(screen.getByRole("textbox", { name: "Write a comment" }), {
      target: { value: "Posted comment" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Post comment" }));
    expect(await screen.findByText("Posted comment")).toBeTruthy();

    await act(async () => {
      finishLoad?.(json([existing]));
    });
    expect(screen.getAllByText("Existing comment")).toHaveLength(1);
    expect(screen.getAllByText("Posted comment")).toHaveLength(1);
  });

  test("defers the comments request until the thread nears the visible area", async () => {
    let triggerIntersection: (() => void) | undefined;
    class TestIntersectionObserver {
      constructor(private callback: IntersectionObserverCallback) {}

      observe(target: Element) {
        triggerIntersection = () =>
          this.callback(
            [{ target, isIntersecting: true } as IntersectionObserverEntry],
            this as unknown as IntersectionObserver,
          );
      }

      disconnect() {}
    }
    vi.stubGlobal("IntersectionObserver", TestIntersectionObserver);

    renderComments(undefined, false);
    expect(fetchMock).not.toHaveBeenCalled();
    expect(screen.queryByText("Loading comments...")).toBeNull();
    expect(screen.queryByText("No comments yet")).toBeNull();

    await act(async () => triggerIntersection?.());
    expect(await screen.findByText("No comments yet")).toBeTruthy();
    expect(fetchMock.mock.calls.map(([request]) => (request as Request).method)).toEqual([
      "GET",
    ]);
  });

  test("does not describe an unavailable update as a connection problem", async () => {
    fetchMock.mockImplementation(async () =>
      json({ detail: "Update not found" }, 404),
    );
    renderComments();

    expect(
      await screen.findByText("This update is no longer available."),
    ).toBeTruthy();
    expect(
      screen.queryByText("Can't reach the server. Check your connection and try again."),
    ).toBeNull();
  });
});
