// AI declaration: Below 50% AI-generated
import { useMutation } from "@tanstack/react-query";
import { Trash2 } from "lucide-react";
import { useState } from "react";
import type { ProjectView } from "@/api/models";
import { deleteProject } from "@/api/projects";
import { DeleteConfirmationDialog } from "@/components/ui/DeleteConfirmationDialog";
import { DialogTrigger } from "@/components/ui/Dialog";
import { requestError } from "@/lib/project-form";

interface DeleteProjectDialogProps {
  project: Pick<ProjectView, "id" | "title">;
  onDeleted: () => Promise<void> | void;
}

export function DeleteProjectDialog({ project, onDeleted }: DeleteProjectDialogProps) {
  const [open, setOpen] = useState(false);
  const deletion = useMutation({
    mutationFn: () => deleteProject(project.id),
    onSuccess: async () => {
      setOpen(false);
      await onDeleted();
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
      title="Delete project"
      description="Are you sure you want to delete this project? This action is permanent. Enter the name of your project to confirm."
      itemLabel="Project name"
      itemName={project.title}
      confirmText={project.title}
      confirmInputLabel="Name of project"
      isPending={deletion.isPending}
      error={deletion.isError ? requestError(deletion.error) : null}
      onConfirm={() => deletion.mutate()}
      trigger={
        <DialogTrigger
          render={
            <button
              type="button"
              aria-label="Delete project"
              className="inline-flex h-11 items-center gap-2 rounded-md border border-[#ead7c7] bg-[#fbf0e4] px-4 text-sm font-semibold text-brand-garnet hover:bg-[#f6e4d2] focus-visible:ring-3 focus-visible:ring-ring/50"
            />
          }
        >
          <Trash2 className="size-4" aria-hidden="true" />
        </DialogTrigger>
      }
    />
  );
}
