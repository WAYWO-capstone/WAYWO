// AI declaration: Below 50% AI-generated
import { api, unwrap } from "@/api/client";
import type { ProjectBanner } from "@/api/models";

export function updateProjectBanner(
  projectId: string,
  uploadId: string,
): Promise<ProjectBanner> {
  return unwrap(
    api.PUT("/projects/{project_id}/banner", {
      params: { path: { project_id: projectId } },
      body: { upload_id: uploadId },
    }),
  );
}

export function removeProjectBanner(projectId: string): Promise<void> {
  return unwrap(
    api.DELETE("/projects/{project_id}/banner", {
      params: { path: { project_id: projectId } },
    }),
  );
}
