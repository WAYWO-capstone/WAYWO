import { Eye, Pencil } from "lucide-react";
import type { ProjectView } from "@/api/models";
import { ProjectDetail } from "@/components/projects/project-detail";

interface ProjectPreviewProps {
  project: ProjectView;
  onBackToEditing: () => void;
}

export function ProjectPreview({ project, onBackToEditing }: ProjectPreviewProps) {
  return (
    <div className="flex flex-1 flex-col">
      <div className="bg-[#f3f4ae] text-brand-mahogany">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-5 py-3 sm:px-8">
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
            <span className="inline-flex items-center gap-2 font-semibold">
              <Eye className="size-4" aria-hidden="true" />
              Preview
            </span>
            <p>This is how your project will look to others. Nothing is public until you publish.</p>
          </div>
          <button
            type="button"
            onClick={onBackToEditing}
            className="inline-flex items-center gap-2 rounded-md border border-brand-garnet bg-white px-4 py-2 text-sm font-semibold text-brand-garnet"
          >
            <Pencil className="size-4" aria-hidden="true" />
            Back to editing
          </button>
        </div>
      </div>

      <ProjectDetail
        project={project}
        isPreview
        showSampleBadge={false}
        isOwner={false}
        isSavingStatus={false}
        statusError={null}
      />
    </div>
  );
}
