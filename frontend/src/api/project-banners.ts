import { api, unwrap } from "@/api/client";
import type { ProjectBanner, ProjectBannerCrop } from "@/api/models";

export function getProjectBanner(projectId: string): Promise<ProjectBanner> {
  return unwrap(
    api.GET("/projects/{project_id}/banner", {
      params: { path: { project_id: projectId } },
    }),
  );
}

export function updateProjectBanner(
  projectId: string,
  cropArea: ProjectBannerCrop,
  uploadId?: string,
): Promise<ProjectBanner> {
  return unwrap(
    api.PUT("/projects/{project_id}/banner", {
      params: { path: { project_id: projectId } },
      body: { crop_area: cropArea, upload_id: uploadId },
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
