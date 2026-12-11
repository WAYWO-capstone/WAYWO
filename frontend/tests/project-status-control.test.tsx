// @vitest-environment jsdom
// AI declaration: 50 or more AI-generated code
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, test, vi } from "vitest";
import ProjectStatusControl from "../src/components/projects/ProjectStatusControl";

afterEach(cleanup);

function openStatusDialog(status: "ACTIVE" | "ARCHIVED" | "DRAFT" | "COMPLETED") {
  const label = {
    ACTIVE: "Active",
    ARCHIVED: "Archived",
    DRAFT: "Draft",
    COMPLETED: "Completed",
  }[status];
  fireEvent.click(screen.getByRole("button", { name: label, exact: true }));
  return screen.getByRole("dialog");
}

describe("ProjectStatusControl", () => {
  test("lets the owner choose a status and confirm the change", async () => {
    const onChange = vi.fn().mockResolvedValue(undefined);
    render(<ProjectStatusControl status="ACTIVE" isOwner isSaving={false} error={null} onChange={onChange} />);

    const dialog = openStatusDialog("ACTIVE");
    expect(within(dialog).getByText("Update Project Status")).toBeTruthy();
    expect(within(dialog).getByText("Current status: Active")).toBeTruthy();

    const completedOption = within(dialog).getByRole("button", { name: /Completed/ });
    expect(completedOption.getAttribute("aria-pressed")).toBe("false");
    fireEvent.click(completedOption);
    expect(completedOption.getAttribute("aria-pressed")).toBe("true");
    expect(onChange).not.toHaveBeenCalled();

    fireEvent.click(within(dialog).getByRole("button", { name: "Update" }));

    expect(onChange).toHaveBeenCalledWith("COMPLETED");
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(screen.getByRole("button", { name: "Active", exact: true })).toBeTruthy();
  });

  test("keeps the dialog open while the status update is pending", async () => {
    let resolveChange!: () => void;
    const onChange = vi.fn(
      () => new Promise<void>((resolve) => {
        resolveChange = resolve;
      }),
    );
    render(<ProjectStatusControl status="ACTIVE" isOwner isSaving={false} error={null} onChange={onChange} />);

    const dialog = openStatusDialog("ACTIVE");
    fireEvent.click(within(dialog).getByRole("button", { name: /Completed/ }));
    fireEvent.click(within(dialog).getByRole("button", { name: "Update" }));

    expect(onChange).toHaveBeenCalledWith("COMPLETED");
    expect(screen.getByRole("dialog")).toBeTruthy();

    resolveChange();
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  });

  test("resets the selected status when the owner cancels", async () => {
    render(<ProjectStatusControl status="ACTIVE" isOwner isSaving={false} error={null} onChange={vi.fn()} />);

    let dialog = openStatusDialog("ACTIVE");
    fireEvent.click(within(dialog).getByRole("button", { name: /Completed/ }));
    fireEvent.click(within(dialog).getByRole("button", { name: "Cancel" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());

    dialog = openStatusDialog("ACTIVE");
    expect(within(dialog).getByRole("button", { name: /Active/ }).getAttribute("aria-pressed")).toBe("true");
    expect(within(dialog).getByRole("button", { name: /Completed/ }).getAttribute("aria-pressed")).toBe("false");
  });

  test("does not offer status changes to visitors", () => {
    render(<ProjectStatusControl status="COMPLETED" isOwner={false} isSaving={false} error={null} onChange={vi.fn()} />);

    expect(screen.getByText("Completed")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Completed", exact: true })).toBeNull();
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  test("lets the owner restore an archived project", async () => {
    const onChange = vi.fn().mockResolvedValue(undefined);
    render(<ProjectStatusControl status="ARCHIVED" isOwner isSaving={false} error={null} onChange={onChange} />);

    const dialog = openStatusDialog("ARCHIVED");
    expect(within(dialog).getByText("Restore Project")).toBeTruthy();
    expect(within(dialog).getByText(/Do you wish to restore this project/)).toBeTruthy();
    fireEvent.click(within(dialog).getByRole("button", { name: "Restore" }));

    expect(onChange).toHaveBeenCalledWith("ACTIVE");
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  });

  test("offers draft publication and completion, but not archiving", () => {
    render(<ProjectStatusControl status="DRAFT" isOwner isSaving={false} error={null} onChange={vi.fn()} />);

    const dialog = openStatusDialog("DRAFT");
    expect(within(dialog).getByRole("button", { name: /Active/ })).toBeTruthy();
    expect(within(dialog).getByRole("button", { name: /Completed/ })).toBeTruthy();
    expect(within(dialog).queryByRole("button", { name: /Archived/ })).toBeNull();
  });

  test.each([
    ["ACTIVE", "ACTIVE"],
    ["COMPLETED", "COMPLETED"],
  ] as const)("lets the owner change a draft to %s", async (nextStatus) => {
    const onChange = vi.fn().mockResolvedValue(undefined);
    render(<ProjectStatusControl status="DRAFT" isOwner isSaving={false} error={null} onChange={onChange} />);

    const dialog = openStatusDialog("DRAFT");
    fireEvent.click(within(dialog).getByRole("button", { name: new RegExp(nextStatus === "ACTIVE" ? "Active" : "Completed") }));
    fireEvent.click(within(dialog).getByRole("button", { name: "Update" }));

    expect(onChange).toHaveBeenCalledWith(nextStatus);
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  });

  test("requires confirmation before archiving a project", async () => {
    const onChange = vi.fn().mockResolvedValue(undefined);
    render(<ProjectStatusControl status="ACTIVE" isOwner isSaving={false} error={null} onChange={onChange} />);

    const statusDialog = openStatusDialog("ACTIVE");
    fireEvent.click(within(statusDialog).getByRole("button", { name: /Archived/ }));
    fireEvent.click(within(statusDialog).getByRole("button", { name: "Update" }));

    expect(onChange).not.toHaveBeenCalled();
    const archiveDialog = screen.getAllByRole("dialog").find((dialog) =>
      within(dialog).queryByText("Archive this project?"),
    );
    expect(archiveDialog).toBeTruthy();
    fireEvent.click(within(archiveDialog!).getByRole("button", { name: "Archive project" }));

    expect(onChange).toHaveBeenCalledWith("ARCHIVED");
    await waitFor(() => expect(screen.queryAllByRole("dialog")).toHaveLength(0));
  });
});
