// AI declaration: Below 50% AI-generated
// Project updates: the history timeline on a project.
import { api, ApiError, unwrap } from "@/api/client";
import type {
  ProjectUpdate,
  NewUpdateComment,
  UpdateComment,
  UpdateMedia,
  UpdateReferenceCreate,
  UpdateSort,
  UpdateType,
} from "@/api/models";

export const UPDATE_PAGE_SIZE = 20;
export const COMMENT_BODY_MAX_LENGTH = 2000;

const updatePath = (projectId: string, updateId: string) => ({
  path: { project_id: projectId, update_id: updateId },
});

export function getProjectHistory(
  projectId: string,
  offset = 0,
  filter?: UpdateType[],
  sort: UpdateSort = "date_desc",
) {
  return unwrap(
    api.GET("/projects/{project_id}/updates", {
      params: {
        path: { project_id: projectId },
        query: {
          limit: UPDATE_PAGE_SIZE,
          offset,
          filter,
          sort,
        },
      },
    }),
  );
}

export async function getAllProjectUpdates(projectId: string): Promise<ProjectUpdate[]> {
  const updates: ProjectUpdate[] = [];
  let offset = 0;
  let total: number | undefined;

  while (total === undefined || offset < total) {
    const page = await getProjectHistory(projectId, offset);
    updates.push(...page.items);
    total = page.total;
    if (page.items.length === 0) break;
    offset += page.items.length;
  }

  return updates;
}

// The API has no endpoint for reading one update yet, so look through the
// project's history. Missing updates fail with 404, as such an endpoint would.
export async function getProjectUpdate(projectId: string, updateId: string) {
  let offset = 0;
  while (true) {
    const page = await getProjectHistory(projectId, offset);
    const update = page.items.find((item) => item.id === updateId);
    if (update) return update;
    offset += page.items.length;
    if (page.items.length === 0 || offset >= page.total) throw new ApiError(404);
  }
}

export interface NewProjectUpdate {
  title: string;
  body: string;
  type: UpdateType;
  references: UpdateReferenceCreate[];
  media_upload_ids?: string[];
}

export function createProjectUpdate(projectId: string, update: NewProjectUpdate) {
  return unwrap(
    api.POST("/projects/{project_id}/updates", {
      params: { path: { project_id: projectId } },
      body: update,
    }),
  );
}

export interface ProjectUpdateChanges {
  title?: string;
  body?: string;
  type?: UpdateType;
  references?: UpdateReferenceCreate[];
  media_upload_ids?: string[];
  deleted_media_ids?: string[];
}

export function updateProjectUpdate(projectId: string, updateId: string, changes: ProjectUpdateChanges) {
  return unwrap(
    api.PATCH("/projects/{project_id}/updates/{update_id}", {
      params: updatePath(projectId, updateId),
      body: changes,
    }),
  );
}

export function deleteProjectUpdate(projectId: string, updateId: string) {
  return unwrap(
    api.DELETE("/projects/{project_id}/updates/{update_id}", {
      params: updatePath(projectId, updateId),
    }),
  );
}

export function getUpdateMedia(projectId: string, updateId: string): Promise<UpdateMedia[]> {
  return unwrap(
    api.GET("/projects/{project_id}/updates/{update_id}/media", {
      params: updatePath(projectId, updateId),
    }),
  );
}

export function getUpdateComments(
  updateId: string,
  signal?: AbortSignal,
): Promise<UpdateComment[]> {
  return unwrap(
    api.GET("/updates/{update_id}/comments", {
      params: { path: { update_id: updateId } },
      signal,
    }),
  );
}

export function createUpdateComment(
  updateId: string,
  comment: NewUpdateComment,
): Promise<UpdateComment> {
  return unwrap(
    api.POST("/updates/{update_id}/comments", {
      params: { path: { update_id: updateId } },
      body: comment,
    }),
  );
}

export function attachUpdateMedia(
  projectId: string,
  updateId: string,
  uploadId: string,
): Promise<UpdateMedia> {
  return unwrap(
    api.POST("/projects/{project_id}/updates/{update_id}/media", {
      params: updatePath(projectId, updateId),
      body: { upload_id: uploadId },
    }),
  );
}

export function deleteUpdateMedia(
  projectId: string,
  updateId: string,
  mediaId: string,
) {
  return unwrap(
    api.DELETE("/projects/{project_id}/updates/{update_id}/media/{media_id}", {
      params: {
        path: {
          project_id: projectId,
          update_id: updateId,
          media_id: mediaId,
        },
      },
    }),
  );
}
