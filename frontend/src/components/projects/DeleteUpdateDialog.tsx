// AI declaration: Below 50% AI-generated
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import type { ProjectUpdate } from "@/api/models";
import { deleteProjectUpdate } from "@/api/updates";
import { Button } from "@/components/ui/Button";
import { DeleteConfirmationDialog } from "@/components/ui/DeleteConfirmationDialog";
import { DialogTrigger } from "@/components/ui/Dialog";
import { updateRequestError } from "@/lib/update-form";

export function DeleteUpdateDialog({ update }: { update: Pick<ProjectUpdate, "id" | "project_id" | "title"> }) {
  const queryClient = useQueryClient();
  const [open, setOpen] = useState(false);
  const deletion = useMutation({
    mutationFn: () => deleteProjectUpdate(update.project_id, update.id),
    onSuccess: async () => {
      setOpen(false);
      await queryClient.invalidateQueries({ queryKey: ["project-history", update.project_id] });
    },
  });

  function onOpenChange(next: boolean) {
    if (deletion.isPending) return;
    setOpen(next);
    if (!next) deletion.reset();
  }

  return (
    <DeleteConfirmationDialog
      open={open}
      onOpenChange={onOpenChange}
      title="Delete update"
      description="Are you sure you want to delete this update? This action is permanent."
      itemLabel="Update"
      itemName={update.title}
      confirmLabel="Delete update"
      isPending={deletion.isPending}
      error={deletion.isError ? updateRequestError(deletion.error) : null}
      onConfirm={() => deletion.mutate()}
      trigger={
        <DialogTrigger
          render={
            <Button
              type="button"
              variant="outline"
              className="h-8 rounded-lg border-destructive px-4 font-semibold text-destructive hover:bg-destructive/10 hover:text-destructive"
            />
          }
        >
          Delete
        </DialogTrigger>
      }
    />
  );
}
