// AI declaration: Below 50% AI-generated
import { api, unwrap } from "@/api/client";
import type { ProjectResource, ProjectResourceLink } from "@/api/models";

const projectPath = (projectId: string) => ({
  path: { project_id: projectId },
});

export function getProjectResources(
  projectId: string,
): Promise<ProjectResource[]> {
  return unwrap(
    api.GET("/projects/{project_id}/resources", {
      params: projectPath(projectId),
    }),
  );
}

export async function getProjectResourceFile(
  projectId: string,
  resourceId: string,
): Promise<Blob> {
  const { download_url } = await unwrap(
    api.GET("/projects/{project_id}/resources/{resource_id}/download", {
      params: { path: { project_id: projectId, resource_id: resourceId } },
    }),
  );

  const response = await fetch(download_url, { credentials: "omit" });
  if (!response.ok) {
    throw new Error(`File download failed with status ${response.status}`);
  }
  return response.blob();
}

export function attachResource(
  projectId: string,
  uploadId: string,
  { title, description }: { title?: string; description?: string } = {},
): Promise<ProjectResource> {
  return unwrap(
    api.POST("/projects/{project_id}/resources", {
      params: projectPath(projectId),
      body: { upload_id: uploadId, title, description },
    }),
  );
}

export function updateResourceDescription(
  projectId: string,
  resourceId: string,
  description: string,
): Promise<ProjectResource> {
  return unwrap(
    api.PATCH("/projects/{project_id}/resources/{resource_id}", {
      params: { path: { project_id: projectId, resource_id: resourceId } },
      body: { description },
    }),
  );
}

export function deleteProjectResource(projectId: string, resourceId: string) {
  return unwrap(
    api.DELETE("/projects/{project_id}/resources/{resource_id}", {
      params: { path: { project_id: projectId, resource_id: resourceId } },
    }),
  );
}

export function getProjectResourceLinks(
  projectId: string,
): Promise<ProjectResourceLink[]> {
  return unwrap(
    api.GET("/projects/{project_id}/resources/links", {
      params: projectPath(projectId),
    }),
  );
}

export function createProjectResourceLink(
  projectId: string,
  title: string,
  url: string,
): Promise<ProjectResourceLink> {
  return unwrap(
    api.POST("/projects/{project_id}/resources/links", {
      params: projectPath(projectId),
      body: { title, url },
    }),
  );
}

export function deleteProjectResourceLink(projectId: string, linkId: string) {
  return unwrap(
    api.DELETE("/projects/{project_id}/resources/links/{link_id}", {
      params: { path: { project_id: projectId, link_id: linkId } },
    }),
  );
}