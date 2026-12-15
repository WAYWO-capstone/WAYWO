// AI declaration: 50% or more AI-generated
// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { Download, Pencil, Trash2 } from "lucide-react";
import { afterEach, describe, expect, test, vi } from "vitest";
import { ActionMenu } from "@/components/ui/ActionMenu";

afterEach(cleanup);

describe("ActionMenu", () => {
  test("renders nothing when there are no actions", () => {
    const { container } = render(
      <ActionMenu actions={[]} triggerLabel="Actions for item" />,
    );
    expect(container.innerHTML).toBe("");
  });

  test("renders a single action directly as an icon button", () => {
    const onDownload = vi.fn();
    render(
      <ActionMenu
        triggerLabel="Actions for file.pdf"
        actions={[
          {
            id: "download",
            label: "Download",
            ariaLabel: "Download file.pdf",
            icon: <Download className="size-4" aria-hidden="true" />,
            onSelect: onDownload,
          },
        ]}
      />,
    );

    expect(screen.queryByRole("button", { name: "Actions for file.pdf" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Download file.pdf" }));
    expect(onDownload).toHaveBeenCalledTimes(1);
  });

  test("renders a 3-dots trigger that opens a menu when there are multiple actions", async () => {
    const onDownload = vi.fn();
    const onEdit = vi.fn();
    const onDelete = vi.fn();
    render(
      <ActionMenu
        triggerLabel="Actions for file.pdf"
        actions={[
          {
            id: "download",
            label: "Download",
            icon: <Download className="size-4" aria-hidden="true" />,
            onSelect: onDownload,
          },
          {
            id: "edit",
            label: "Edit description",
            icon: <Pencil className="size-4" aria-hidden="true" />,
            onSelect: onEdit,
          },
          {
            id: "delete",
            label: "Delete",
            icon: <Trash2 className="size-4" aria-hidden="true" />,
            variant: "destructive",
            separatorBefore: true,
            onSelect: onDelete,
          },
        ]}
      />,
    );

    const trigger = screen.getByRole("button", { name: "Actions for file.pdf" });
    fireEvent.click(trigger);

    expect(await screen.findByRole("menuitem", { name: "Download" })).toBeTruthy();
    expect(screen.getByRole("menuitem", { name: "Edit description" })).toBeTruthy();

    fireEvent.click(screen.getByRole("menuitem", { name: "Delete" }));
    expect(onDelete).toHaveBeenCalledTimes(1);
    expect(onDownload).not.toHaveBeenCalled();
    expect(onEdit).not.toHaveBeenCalled();
  });
});
