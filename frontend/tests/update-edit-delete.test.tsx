// AI declaration: Below 50% AI-generated
// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import type { ReactNode } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import { EditUpdateForm } from "@/components/projects/EditUpdateForm";
import { UpdateHistory } from "@/components/projects/UpdateHistory";
import { UpdateTimeline } from "@/components/projects/UpdateItem";
import type { ProjectUpdate } from "@/api/models";

const navigate = vi.hoisted(() => vi.fn());

vi.mock("@tanstack/react-router", () => ({
  Link: ({ children, to, search, ...props }: { children: ReactNode; to: string; search?: Record<string, string> }) => (
    <a href={`${to}?${new URLSearchParams(search)}`} {...props}>{children}</a>
  ),
  useNavigate: () => navigate,
}));

const PROJECT = { id: "p1", title: "A cool project", summary: "A cool summary.", status: "DRAFT" as const };

function makeUpdate(overrides: Partial<ProjectUpdate> = {}): ProjectUpdate {
  return {
    id: "u1",
    project_id: "p1",
    author_id: "a1",
    title: "Base finished",
    body: "Finished the base.",
    type: "PROGRESS",
    public: true,
    created_at: "2026-05-14T12:00:00Z",
    updated_at: "2026-05-14T12:00:00Z",
    author: { username: "Anna Ji", profile_picture_link: null },
    ...overrides,
  };
}

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status });
}

function historyResponse(items: ProjectUpdate[] = []) {
  return json({ items, total: items.length, limit: 20, offset: 0 });
}

// The requests that change data, as [method, path, parsed body].
async function writes(fetchMock: ReturnType<typeof vi.fn>) {
  const sent = fetchMock.mock.calls
    .map(([request]) => request as Request)
    .filter((request) => request.method !== "GET");
  return Promise.all(
    sent.map(async (request) => {
      const text = await request.clone().text();
      return [request.method, new URL(request.url).pathname, text ? JSON.parse(text) : undefined];
    }),
  );
}

function renderWithQueries(ui: ReactNode) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(<QueryClientProvider client={client}>{ui}</QueryClientProvider>);
}

let fetchMock: ReturnType<typeof vi.fn>;

beforeEach(() => {
  navigate.mockReset();
  fetchMock = vi.fn(async () => historyResponse());
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("update card", () => {
  test("only shows Edit and Delete to someone who can manage the update", () => {
    renderWithQueries(<UpdateTimeline updates={[makeUpdate()]} />);
    expect(screen.queryByRole("button", { name: "Delete" })).toBeNull();
    expect(screen.queryByRole("link", { name: /edit/i })).toBeNull();
    cleanup();

    renderWithQueries(<UpdateTimeline updates={[makeUpdate()]} canManage />);
    expect(screen.getByRole("button", { name: "Delete" })).toBeTruthy();
    expect(screen.getByRole("link", { name: /edit/i }).getAttribute("href")).toBe("/edit-update?projectId=p1&updateId=u1");
  });

  test("the owner sees an edit icon and can click the title or text to edit", () => {
    renderWithQueries(<UpdateTimeline updates={[makeUpdate()]} canManage />);
    expect(screen.getByRole("link", { name: "Edit Base finished" }).getAttribute("href")).toBe(
      "/edit-update?projectId=p1&updateId=u1",
    );

    fireEvent.click(screen.getByRole("heading", { name: "Base finished" }));
    expect(navigate).toHaveBeenLastCalledWith({ to: "/edit-update", search: { projectId: "p1", updateId: "u1" } });

    navigate.mockReset();
    fireEvent.click(screen.getByText("Finished the base."));
    expect(navigate).toHaveBeenLastCalledWith({ to: "/edit-update", search: { projectId: "p1", updateId: "u1" } });
  });

  test("selecting the text does not open the editor", () => {
    renderWithQueries(<UpdateTimeline updates={[makeUpdate()]} canManage />);
    const selection = vi.spyOn(window, "getSelection").mockReturnValue({ toString: () => "Finished" } as Selection);
    fireEvent.click(screen.getByText("Finished the base."));
    expect(navigate).not.toHaveBeenCalled();
    selection.mockRestore();
  });

  test("clicking the title or text does nothing for someone who cannot manage the update", () => {
    renderWithQueries(<UpdateTimeline updates={[makeUpdate()]} />);
    fireEvent.click(screen.getByRole("heading", { name: "Base finished" }));
    fireEvent.click(screen.getByText("Finished the base."));
    expect(navigate).not.toHaveBeenCalled();
  });

  test("shows the edited date only after an edit", () => {
    renderWithQueries(<UpdateTimeline updates={[makeUpdate()]} />);
    expect(screen.getByText(/^Posted/)).toBeTruthy();
    expect(screen.queryByText(/^Edited/)).toBeNull();
    cleanup();

    renderWithQueries(<UpdateTimeline updates={[makeUpdate({ updated_at: "2026-05-20T12:00:00Z" })]} />);
    expect(screen.getByText(/^Edited/)).toBeTruthy();
  });
});

describe("deleting an update", () => {
  function historyResponse(items: ProjectUpdate[]) {
    return json({ items, total: items.length, limit: 20, offset: 0 });
  }

  async function openDialog() {
    renderWithQueries(<UpdateHistory projectId="p1" canManage />);
    fireEvent.click(await screen.findByRole("button", { name: "Delete" }));
    return screen.findByRole("dialog");
  }

  test("asks for confirmation, and Cancel deletes nothing", async () => {
    fetchMock.mockImplementation(async () => historyResponse([makeUpdate()]));

    const dialog = await openDialog();
    expect(within(dialog).getByText(/permanent/)).toBeTruthy();
    fireEvent.click(within(dialog).getByRole("button", { name: "Cancel" }));

    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(await writes(fetchMock)).toEqual([]);
    expect(screen.getByText("Base finished")).toBeTruthy();
  });

  test("confirming deletes the update and removes it from the history", async () => {
    let items = [makeUpdate()];
    fetchMock.mockImplementation(async (request: Request) => {
      if (request.method === "DELETE") {
        items = [];
        return new Response(null, { status: 204 });
      }
      return historyResponse(items);
    });

    const dialog = await openDialog();
    fireEvent.click(within(dialog).getByRole("button", { name: "Delete update" }));

    await screen.findByText("No updates were found.");
    expect(await writes(fetchMock)).toEqual([["DELETE", "/api/projects/p1/updates/u1", undefined]]);
  });

  test("keeps the update and explains when the server refuses", async () => {
    fetchMock.mockImplementation(async (request: Request) =>
      request.method === "DELETE" ? json({ detail: "You do not own this update" }, 403) : historyResponse([makeUpdate()]),
    );

    const dialog = await openDialog();
    fireEvent.click(within(dialog).getByRole("button", { name: "Delete update" }));

    expect((await within(dialog).findByRole("alert")).textContent).toContain("You can only change your own updates.");
    expect(screen.getByRole("heading", { name: "Base finished", hidden: true })).toBeTruthy();
  });
});

describe("editing an update", () => {
  function renderForm() {
    renderWithQueries(<EditUpdateForm project={PROJECT} update={makeUpdate()} />);
  }

  test("is pre-filled, and saving is unavailable until something changes", () => {
    renderForm();

    expect((screen.getByLabelText(/Update title/) as HTMLInputElement).value).toBe("Base finished");
    expect((screen.getByLabelText(/Detailed content/) as HTMLTextAreaElement).value).toBe("Finished the base.");
    expect((screen.getByRole("radio", { name: "Progress" }) as HTMLInputElement).checked).toBe(true);
    expect((screen.getByRole("button", { name: "Save changes" }) as HTMLButtonElement).disabled).toBe(true);
  });

  test("shows incoming relationships read-only", () => {
    const update = makeUpdate({
      incoming_references: [{
        linked_update_id: "solution-1",
        title: "Reinforced the support",
        type: "SOLUTION",
        reason: "SOLVED_BY",
      }],
    });
    renderWithQueries(<EditUpdateForm project={PROJECT} update={update} />);

    expect(screen.getByRole("heading", { name: "Linked updates" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Links to this update" })).toBeTruthy();
    expect(screen.getByText("Reinforced the support")).toBeTruthy();
    expect(screen.getByText("Solved by")).toBeTruthy();
    expect(screen.getByText("Solution", { selector: "span" }).className).toContain("bg-update-solution");
    expect(screen.queryByRole("button", { name: /remove link to reinforced/i })).toBeNull();
    expect((screen.getByRole("button", { name: "Save changes" }) as HTMLButtonElement).disabled).toBe(true);
  });

  test("Save changes sends only the changed fields and stays on the page", async () => {
    fetchMock.mockImplementation(async (request: Request) =>
      request.method === "PATCH"
        ? json(makeUpdate({ title: "New title", type: "DECISION" }))
        : historyResponse(),
    );
    renderForm();

    fireEvent.change(screen.getByLabelText(/Update title/), { target: { value: "  New title " } });
    fireEvent.click(screen.getByRole("radio", { name: "Decision" }));
    fireEvent.click(screen.getByRole("button", { name: "Save changes" }));

    await screen.findByRole("status");
    expect(await writes(fetchMock)).toEqual([["PATCH", "/api/projects/p1/updates/u1", { title: "New title", type: "DECISION" }]]);
    expect((screen.getByLabelText(/Update title/) as HTMLInputElement).value).toBe("New title");
    expect(navigate).not.toHaveBeenCalled();
  });

  test("Save & close returns to the project", async () => {
    fetchMock.mockImplementation(async (request: Request) =>
      request.method === "PATCH"
        ? json(makeUpdate({ body: "More detail." }))
        : historyResponse(),
    );
    renderForm();

    fireEvent.change(screen.getByLabelText(/Detailed content/), { target: { value: "More detail." } });
    fireEvent.click(screen.getByRole("button", { name: "Save & close" }));

    await waitFor(() => expect(navigate).toHaveBeenCalledWith({ to: "/view-project", search: { projectId: "p1" } }));
    expect(await writes(fetchMock)).toEqual([["PATCH", "/api/projects/p1/updates/u1", { body: "More detail." }]]);
  });

  test("does not send blank required fields", async () => {
    renderForm();

    fireEvent.change(screen.getByLabelText(/Detailed content/), { target: { value: "   " } });
    fireEvent.click(screen.getByRole("button", { name: "Save changes" }));

    expect(screen.getByText("Add a description")).toBeTruthy();
    expect(document.activeElement).toBe(screen.getByLabelText(/Detailed content/));
    expect(await writes(fetchMock)).toEqual([]);
  });

  test("uses the same title rule as creating an update", async () => {
    renderForm();

    fireEvent.change(screen.getByLabelText(/Update title/), { target: { value: "ab" } });
    fireEvent.click(screen.getByRole("button", { name: "Save changes" }));

    expect(screen.getByText("Title needs at least 3 characters")).toBeTruthy();
    expect(await writes(fetchMock)).toEqual([]);
  });

  test("keeps what was typed and explains when the server refuses", async () => {
    fetchMock.mockImplementation(async (request: Request) =>
      request.method === "PATCH"
        ? json({ detail: "You do not own this update" }, 403)
        : historyResponse(),
    );
    renderForm();

    fireEvent.change(screen.getByLabelText(/Update title/), { target: { value: "New title" } });
    fireEvent.click(screen.getByRole("button", { name: "Save changes" }));

    expect((await screen.findByRole("alert")).textContent).toContain("You can only change your own updates.");
    expect((screen.getByLabelText(/Update title/) as HTMLInputElement).value).toBe("New title");
  });

  test("Cancel leaves without saving", () => {
    renderForm();

    fireEvent.change(screen.getByLabelText(/Update title/), { target: { value: "New title" } });
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));

    expect(fetchMock.mock.calls.some(([request]) => (request as Request).method !== "GET")).toBe(false);
    expect(navigate).toHaveBeenCalledWith({ to: "/view-project", search: { projectId: "p1" } });
  });

  test("removing all references sends an empty replacement list", async () => {
    const target = makeUpdate({ id: "target-1", title: "A problem", type: "PROBLEM" });
    const linked = makeUpdate({
      type: "SOLUTION",
      outgoing_references: [{
        linked_update_id: target.id,
        title: target.title,
        type: target.type,
        reason: "RELATED_TO",
      }],
    });
    fetchMock.mockImplementation(async (request: Request) => {
      if (request.method === "PATCH") return json(makeUpdate({ type: "SOLUTION" }));
      return historyResponse([linked, target]);
    });
    renderWithQueries(<EditUpdateForm project={PROJECT} update={linked} />);

    fireEvent.click(await screen.findByRole("button", { name: "Remove link to A problem" }));
    fireEvent.click(screen.getByRole("button", { name: "Save changes" }));

    await screen.findByRole("status");
    expect(await writes(fetchMock)).toEqual([
      ["PATCH", "/api/projects/p1/updates/u1", { references: [] }],
    ]);
  });
});
