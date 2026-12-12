// AI declaration: Below 50% AI-generated
import { Link } from "@tanstack/react-router";
import { Bell, Bookmark, Pencil } from "lucide-react";
import { useState, type ReactNode } from "react";
import { DeleteProjectDialog } from "@/components/projects/DeleteProjectDialog";
import { ProjectStatusControl } from "@/components/projects/ProjectStatusControl";
import { ProjectResources } from "@/components/projects/resources/ProjectResources";
import { UpdateHistory } from "@/components/projects/UpdateHistory";
import type { ProjectUpdate, ProjectView } from "@/api/models";
import ProjectBanner from "./ProjectBanner";
import BannerEditor from "./BannerEditor";

interface ProjectDetailProps {
  project: ProjectView;
  targetUpdateId?: string;
  isPreview: boolean;
  previewUpdates?: ProjectUpdate[];
  updatesEmptyState?: ReactNode;
  resourcesEmptyState?: ReactNode;
  isOwner: boolean;
  isSavingStatus: boolean;
  statusError: string | null;
  onStatusChange?: (status: ProjectView["status"]) => Promise<void>;
  onDeleted?: () => Promise<void>;
}

function formatDate(value: string) {
  return new Date(value).toLocaleDateString(undefined, {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

export function ProjectDetail({ project, ...props }: ProjectDetailProps) {
  return <ProjectDetailContent key={project.id} project={project} {...props} />;
}

function ProjectDetailContent({
  project,
  targetUpdateId,
  isPreview,
  previewUpdates,
  updatesEmptyState,
  resourcesEmptyState,
  isOwner,
  isSavingStatus,
  statusError,
  onStatusChange,
  onDeleted,
}: ProjectDetailProps) {
  const [banner, setBanner] = useState(project.banner ?? null);

  return (
    <div className="flex-1 bg-white">
      <ProjectBanner banner={banner} />
      <section className="mx-auto max-w-7xl px-5 py-5 sm:px-8">
        {isOwner && !isPreview && (
          <BannerEditor
            projectId={project.id}
            banner={banner}
            onBannerChange={setBanner}
          />
        )}
        <div className="flex flex-col gap-5 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <div className="flex flex-wrap items-baseline gap-x-6 gap-y-1">
              <h1 className="text-3xl font-bold tracking-tight text-brand-mahogany sm:text-4xl">
                {project.title}
              </h1>
              <p className="text-lg font-semibold text-brand-garnet">
                {project.summary}
              </p>
            </div>
            <div className="mt-2 flex flex-wrap items-center gap-3">
              {project.author.profile_picture_link ? (
                <img
                  src={project.author.profile_picture_link}
                  alt=""
                  className="size-8 rounded-full object-cover"
                />
              ) : (
                <span
                  aria-hidden="true"
                  className="flex size-8 items-center justify-center rounded-full bg-brand-garnet/10 text-xs font-semibold text-brand-garnet"
                >
                  {project.author.username.slice(0, 1).toUpperCase()}
                </span>
              )}
              <span className="text-sm font-semibold text-brand-garnet">
                by {project.author.username}
              </span>
              {onStatusChange ? (
                <ProjectStatusControl
                  status={project.status}
                  isOwner={isOwner}
                  isSaving={isSavingStatus}
                  error={statusError}
                  onChange={onStatusChange}
                />
              ) : (
                <span className="rounded-full bg-[#f3f4ae] px-3 py-1 text-xs capitalize">
                  {project.status.toLowerCase()}
                </span>
              )}
            </div>
          </div>

          <div className="flex items-center gap-3 sm:pr-2">
            {isOwner && (
              <Link
                to="/edit-project"
                search={{ projectId: project.id }}
                className="inline-flex h-11 items-center gap-2 rounded-md bg-primary px-4 text-sm font-semibold text-primary-foreground hover:bg-primary/80 focus-visible:ring-3 focus-visible:ring-ring/50"
              >
                <Pencil className="size-4" aria-hidden="true" />
                Edit project
              </Link>
            )}
            {isOwner && onDeleted && (
              <DeleteProjectDialog project={project} onDeleted={onDeleted} />
            )}
            <button
              type="button"
              aria-label="Notifications"
              title="Notifications"
              className="flex size-11 items-center justify-center rounded-md border border-[#ead7c7] bg-[#fbf0e4] text-brand-mahogany hover:bg-[#f6e4d2]"
            >
              <Bell className="size-5" aria-hidden="true" />
            </button>
            <button
              type="button"
              aria-label="Save project"
              title="Save project"
              className="flex size-11 items-center justify-center rounded-md border border-[#ead7c7] bg-[#fbf0e4] text-brand-mahogany hover:bg-[#f6e4d2]"
            >
              <Bookmark className="size-5" aria-hidden="true" />
            </button>
          </div>
        </div>
      </section>

      <nav aria-label="Project sections" className="border-b border-[#d9c8bc]">
        <div className="mx-auto flex max-w-7xl gap-10 px-5 sm:px-8">
          <span
            aria-current="page"
            className="border-b-2 border-brand-garnet px-2 py-3 text-base font-semibold text-brand-mahogany"
          >
            Activity
          </span>
          <span className="px-2 py-3 text-base font-semibold text-brand-mahogany">
            Knowledge
          </span>
          <span className="px-2 py-3 text-base font-semibold text-brand-mahogany">
            Discussion
          </span>
        </div>
      </nav>

      <div className="mx-auto grid max-w-7xl gap-5 px-5 py-8 sm:px-8 lg:grid-cols-[240px_minmax(0,1fr)_240px] lg:gap-8">
        <aside className="h-fit min-h-[340px] rounded-lg border border-border bg-[#fffdfa] p-4">
          <h2 className="text-lg font-bold text-brand-mahogany">Description</h2>
          <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-foreground">
            {project.description || "No description provided."}
          </p>

          <h3 className="mt-7 text-lg font-bold text-brand-mahogany">
            Details
          </h3>
          <p className="mt-3 text-sm font-semibold text-brand-garnet">
            Category:{" "}
            <span className="font-normal">{project.category.name}</span>
          </p>
          <p className="mt-4 text-sm font-semibold text-brand-garnet">
            Started:{" "}
            <span className="font-normal">
              {formatDate(project.created_at)}
            </span>
          </p>

          <h3 className="mt-6 text-lg font-bold text-brand-mahogany">Tags</h3>
          {project.tags.length ? (
            <ul className="mt-2 flex flex-wrap gap-2">
              {project.tags.map((tag) => (
                <li
                  key={tag.id}
                  className="rounded-full border border-border px-3 py-1 text-xs text-brand-mahogany"
                >
                  {tag.name}
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-sm text-muted-foreground">No tags</p>
          )}
        </aside>

        <UpdateHistory
          projectId={isPreview ? undefined : project.id}
          targetUpdateId={isPreview ? undefined : targetUpdateId}
          previewUpdates={previewUpdates}
          emptyState={updatesEmptyState}
          canManage={isOwner}
          projectStatus={project.status}
          showComments={!isPreview}
          projectMakerUsername={project.author.username}
        />

        <ProjectResources
          projectId={isPreview ? undefined : project.id}
          isOwner={isOwner}
          emptyState={resourcesEmptyState}
        />
      </div>
    </div>
  );
}
