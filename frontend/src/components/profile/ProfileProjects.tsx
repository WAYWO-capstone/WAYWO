// AI declaration: No substantial AI-generated code
import { FolderOpen } from "lucide-react";
import { useId, useState } from "react";
import { ProjectCard, projectCardStatus } from "@/components/projects/ProjectCard";
import { cn } from "@/lib/utils";

// Fields used by the project cards.
export interface ProfileProject {
  id: string;
  title: string;
  summary: string;
  category: string;
  status: "active" | "completed";
  createdAt: string;
}

type Filter = "all" | ProfileProject["status"];
type Sort = "newest" | "oldest";

export function ProfileProjects({ projects }: {
  projects: readonly ProfileProject[];
}) {
  const [filter, setFilter] = useState<Filter>("all");
  const [sort, setSort] = useState<Sort>("newest");
  const resultsId = useId();
  // Keep tab counts based on the full list.
  const counts = {
    all: projects.length,
    active: projects.filter((p) => p.status === "active").length,
    completed: projects.filter((p) => p.status === "completed").length,
  };
  // Filter first so sorting leaves the original list alone.
  const visible = projects
    .filter((p) => filter === "all" || p.status === filter)
    .sort((a, b) => {
      const difference = (Date.parse(b.createdAt) || 0) - (Date.parse(a.createdAt) || 0);
      return sort === "newest" ? difference : -difference;
    });

  return (
    <section aria-labelledby="projects-heading" className="mt-7">
      <h2 id="projects-heading" className="text-2xl font-bold tracking-tight">Projects</h2>
      <div className="mt-4 flex flex-wrap items-center justify-between gap-x-4 gap-y-3 border-b">
        <div role="group" aria-label="Filter projects" className="flex gap-4 sm:gap-8">
          {([
            ["all", "All projects"], ["active", "Active"], ["completed", "Completed"],
          ] as const).map(([value, label]) => (
            <button
              key={value}
              type="button"
              aria-pressed={filter === value}
              aria-controls={resultsId}
              onClick={() => setFilter(value)}
              className={cn(
                "-mb-px flex min-h-11 items-center gap-1.5 border-b-2 border-transparent pb-2 text-sm outline-none hover:text-brand-rust focus-visible:rounded focus-visible:ring-2 focus-visible:ring-ring sm:gap-2 sm:text-base",
                filter === value && "border-primary font-bold",
              )}
            >
              {label}
              <span className="min-w-7 rounded-full bg-[#f5e4cf] px-2 py-0.5 text-center text-sm text-brand-mahogany">
                {counts[value]}
              </span>
            </button>
          ))}
        </div>
        <label className="mb-2 ml-auto text-sm text-muted-foreground">
          <span className="sr-only">Sort projects</span>
          <select
            value={sort}
            onChange={(event) => setSort(event.target.value as Sort)}
            className="min-h-9 rounded-md border bg-background py-1.5 pr-3 pl-2 outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:opacity-60"
          >
            <option value="newest">Newest first</option>
            <option value="oldest">Oldest first</option>
          </select>
        </label>
      </div>
      <div id={resultsId} className="pt-6">
        <p role="status" className="sr-only">{visible.length} {filter === "all" ? "" : `${filter} `}projects shown.</p>
        {visible.length > 0 ? (
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {visible.map((project) => (
              <ProjectCard
                key={project.id}
                projectId={project.id}
                title={project.title}
                category={project.category}
                summary={project.summary}
                status={projectCardStatus(
                  project.status === "completed" ? "COMPLETED" : "ACTIVE",
                  null,
                  "published",
                )}
              />
            ))}
          </div>
        ) : (
          <div className="rounded-2xl border border-dashed px-6 py-16 text-center">
            <FolderOpen aria-hidden="true" className="mx-auto size-9 text-brand-rust/70" />
            <p className="mt-4 font-semibold">
              {filter === "all" ? "No projects yet" : `No ${filter} projects yet`}
            </p>
            <p className="mt-2 text-sm text-muted-foreground">
              Check back later to see what this creator is making.
            </p>
          </div>
        )}
      </div>
    </section>
  );
}

