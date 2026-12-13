// AI declaration: 50% or more AI-generated
import { Link } from "@tanstack/react-router";
import type { ProjectResult } from "@/api/models";
import type { ProjectList } from "@/components/projects/ProjectListTabs";
import { archivedAtLabel } from "@/lib/project-status";

export function projectCardStatus(
  status: ProjectResult["status"],
  archivedAt: string | null,
  list: ProjectList,
) {
  if (list === "drafts") return "Draft";
  if (list === "archived") return archivedAtLabel(archivedAt) ?? "Archived";
  return status === "COMPLETED" ? "Completed" : "Published";
}

export function ProjectCard({
  projectId,
  title,
  category,
  summary,
  status,
}: {
  projectId: string;
  title: string;
  category: string;
  summary: string;
  status: string;
}) {
  return (
    <article className="rounded-xl border bg-card">
      <Link
        to="/view-project"
        search={{ projectId }}
        aria-label={`View full project: ${title}`}
        className="block rounded-xl p-5 outline-none focus-visible:ring-3 focus-visible:ring-ring"
      >
        <p className="text-xs font-medium text-muted-foreground">{category}</p>
        <h3 className="mt-2 text-lg font-bold">{title}</h3>
        <p className="mt-2 line-clamp-3 text-sm text-muted-foreground">{summary}</p>
        <p className="mt-4 text-xs font-medium text-brand-rust">{status}</p>
        <span className="mt-4 inline-block text-sm font-semibold text-primary underline underline-offset-4">
          View full project
        </span>
      </Link>
    </article>
  );
}
