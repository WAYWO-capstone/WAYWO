// AI declaration: Below 50% AI-generated
// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, test, vi } from "vitest";
import { DeleteConfirmationDialog } from "@/components/ui/DeleteConfirmationDialog";

afterEach(() => {
  cleanup();
});

describe("DeleteConfirmationDialog", () => {
  test("enables Confirm immediately when no typed confirmation is required", () => {
    const onConfirm = vi.fn();
    const onOpenChange = vi.fn();

    render(
      <DeleteConfirmationDialog
        open
        onOpenChange={onOpenChange}
        title="Delete file"
        description="Are you sure you want to delete this file? This action is permanent."
        itemLabel="File"
        itemName="manual.pdf"
        onConfirm={onConfirm}
      />,
    );

    const dialog = screen.getByRole("dialog");
    expect(within(dialog).getByText("manual.pdf")).toBeTruthy();
    expect(within(dialog).queryByRole("textbox")).toBeNull();

    const confirmButton = within(dialog).getByRole("button", { name: "Confirm" }) as HTMLButtonElement;
    expect(confirmButton.disabled).toBe(false);

    fireEvent.click(confirmButton);
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });

  test("requires exact trimmed case-sensitive text match when confirmText is provided", () => {
    const onConfirm = vi.fn();

    render(
      <DeleteConfirmationDialog
        open
        onOpenChange={vi.fn()}
        title="Delete project"
        description="Enter the name of your project to confirm."
        itemLabel="Project name"
        itemName="My Project"
        confirmText="My Project"
        confirmInputLabel="Name of project"
        onConfirm={onConfirm}
      />,
    );

    const dialog = screen.getByRole("dialog");
    const input = within(dialog).getByLabelText("Name of project");
    const confirmButton = within(dialog).getByRole("button", { name: "Confirm" }) as HTMLButtonElement;

    expect(confirmButton.disabled).toBe(true);

    fireEvent.change(input, { target: { value: "my project" } });
    expect(confirmButton.disabled).toBe(true);

    fireEvent.change(input, { target: { value: "  My Project  " } });
    expect(confirmButton.disabled).toBe(false);

    fireEvent.click(confirmButton);
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });

  test("shows error message and disables buttons while pending", () => {
    render(
      <DeleteConfirmationDialog
        open
        onOpenChange={vi.fn()}
        title="Delete file"
        description="Are you sure?"
        isPending
        error="Something went wrong."
        onConfirm={vi.fn()}
      />,
    );

    const dialog = screen.getByRole("dialog");
    expect(within(dialog).getByRole("alert").textContent).toContain("Something went wrong.");
    expect((within(dialog).getByRole("button", { name: "Cancel" }) as HTMLButtonElement).disabled).toBe(true);
    expect((within(dialog).getByRole("button", { name: "Deleting..." }) as HTMLButtonElement).disabled).toBe(true);
  });
});
