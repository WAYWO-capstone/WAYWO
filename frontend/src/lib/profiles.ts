// AI declaration: No substantial AI-generated code
import { queryOptions, useQuery } from "@tanstack/react-query";
import type { ProjectResult } from "@/api/models";
import { getPublicProfile, getPublicProjects } from "@/api/users";
import type { ProfileProject } from "@/components/profile/ProfileProjects";

export function publicProfileOptions(username: string) {
  return queryOptions({
    // Reuse the cache for usernames that differ only by case.
    queryKey: ["public-profile", username.toLowerCase()] as const,
    // Pass cancellation through to fetch.
    queryFn: ({ signal }) => getPublicProfile(username, signal),
  });
}

export function usePublicProfile(username: string) {
  return useQuery(publicProfileOptions(username));
}

export function publicProjectsOptions(username: string) {
  return queryOptions({
    queryKey: ["public-projects", username.toLowerCase()] as const,
    queryFn: ({ signal }) => getPublicProjects(username, signal),
  });
}

export function usePublicProjects(username: string) {
  return useQuery(publicProjectsOptions(username));
}

const PROFILE_PROJECT_STATUS = {
  ACTIVE: "active",
  COMPLETED: "completed",
} as const;

function profileProjectStatus(status: ProjectResult["status"]) {
  if (status !== "ACTIVE" && status !== "COMPLETED") return null;
  return PROFILE_PROJECT_STATUS[status];
}

// the card shows the short summary and sorts by when the project was published
export function toProfileProjects(projects: ProjectResult[]): ProfileProject[] {
  return projects.flatMap((project) => {
    const status = profileProjectStatus(project.status);
    if (!status) return [];
    return [
      {
        id: project.id,
        title: project.title,
        description: project.summary,
        category: project.category.name,
        status,
        imageUrl: null,
        createdAt: project.published_at ?? project.created_at,
        href: `/view-project?projectId=${project.id}`,
      },
    ];
  });
}
