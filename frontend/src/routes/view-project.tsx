// AI declaration: Below 50% AI-generated
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { CircleAlert, LoaderCircle } from "lucide-react";
import { ProjectDetail } from "@/components/projects/ProjectDetail";
import { ApiError } from "@/api/client";
import {
  getProject,
  archiveProject,
  publishProject,
  restoreProject,
  updateProjectStatus,
} from "@/api/projects";
import type { ProjectView } from "@/api/models";
import { PREVIEW_PROJECT, PREVIEW_UPDATES } from "@/temp-mock-data";
import { PartialStatusChangeError, statusChangeError, statusChangeSteps } from "@/lib/project-status";


export const Route = createFileRoute("/view-project")({
  validateSearch: (
    search: Record<string, unknown>,
  ): { projectId: string | undefined; updateId?: string } => ({
    projectId: typeof search.projectId === "string" ? search.projectId : undefined,
    ...(typeof search.updateId === "string"
      ? { updateId: search.updateId }
      : {}),
  }),
  component: ViewProjectPage,
});

function ViewProjectPage() {
  const { projectId, updateId } = Route.useSearch();
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  const projectQuery = useQuery({
    queryKey: ["project", projectId],
    queryFn: () => getProject(projectId!),
    enabled: Boolean(projectId),
  });
  const project = projectId ? projectQuery.data : PREVIEW_PROJECT;
  const statusMutation = useMutation({
    mutationFn: async (nextStatus: ProjectView["status"]) => {
      if (!projectId || !project) throw new Error("Project is not loaded");
      if (nextStatus === "ARCHIVED") {
        await archiveProject(projectId);
        return;
      }
      if (project.status === "ARCHIVED") {
        await restoreProject(projectId);
        return;
      }
      let published = false;
      try {
        for (const step of statusChangeSteps(project.status, nextStatus)) {
          if (step.type === "publish") {
            await publishProject(projectId);
            published = true;
          } else await updateProjectStatus(projectId, step.status);
        }
      } catch (cause) {
        if (published) throw new PartialStatusChangeError("Published, but the status was not updated", { cause });
        throw cause;
      }
    },
    onSettled: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["project", projectId] }),
        queryClient.invalidateQueries({ queryKey: ["my-projects"] }),
      ]);
    },
  });
  const isOwner = Boolean(projectId && project?.is_owner);

  if (projectId && projectQuery.isLoading) {
    return <div className="flex flex-1 items-center justify-center gap-2 py-20 text-muted-foreground"><LoaderCircle className="size-5 animate-spin" />Loading project...</div>;
  }

  if (projectQuery.isError || !project) {
    const status = projectQuery.error instanceof ApiError ? projectQuery.error.status : undefined;
    const message = status === 401
      ? "Your session has expired. Log in again to view this project."
      : status === 404
        ? "This project was not found or you do not have access to it."
        : status
          ? `Could not load this project (server returned ${status}).`
          : "Could not load this project. Check your connection and try again.";

    return <div role="alert" className="mx-auto flex w-full max-w-7xl items-center gap-2 px-6 py-16 text-destructive"><CircleAlert className="size-5" />{message}</div>;
  }

  return (
    <ProjectDetail
      project={project}
      targetUpdateId={updateId}
      isPreview={!projectId}
      previewUpdates={PREVIEW_UPDATES}
      isOwner={isOwner}
      isSavingStatus={statusMutation.isPending}
      statusError={statusMutation.error ? statusChangeError(statusMutation.error) : null}
      onStatusChange={(status) => statusMutation.mutateAsync(status).then(() => { projectQuery.refetch() })}
      onDeleted={async () => {
        await navigate({ to: "/projects" });
        queryClient.removeQueries({ queryKey: ["project", projectId] });
        await queryClient.invalidateQueries({ queryKey: ["my-projects"] });
      }}
    />
  );
}
