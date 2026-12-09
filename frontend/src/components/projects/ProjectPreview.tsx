// AI declaration: No substantial AI-generated code
import { Check, Circle, Eye, Pencil } from "lucide-react";
import type { ProjectInput, ProjectView } from "@/api/models";
import { Button } from "@/components/ui/Button";
import { ProjectDetail } from "@/components/projects/ProjectDetail";

interface ProjectPreviewProps {
  project: ProjectView;
  onBackToEditing: () => void;
  publishForm: {
    id: string;
    fields: ProjectInput;
    canPublish: boolean;
    disabled: boolean;
    isPublishing: boolean;
    error: string;
  };
}

export function ProjectPreview({
  project,
  onBackToEditing,
  publishForm,
}: ProjectPreviewProps) {
  const { title, summary, description, category_id } = publishForm.fields;
  const checklist = [
    { label: "Title", filled: Boolean(title.trim()) },
    { label: "Summary", filled: Boolean(summary.trim()) },
    { label: "Description", filled: Boolean(description.trim()) },
    { label: "Category", filled: Boolean(category_id) },
  ];
  return (
    <div className="flex flex-1 flex-col">
      <div className="sticky top-[calc(4rem_+_1px)] z-30 bg-[#f3f4ae] text-brand-mahogany">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-5 py-3 sm:px-8">
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-base font-bold text-brand-garnet">
            <span className="inline-flex items-center gap-2">
              <Eye className="size-4" aria-hidden="true" />
              Preview
            </span>
            <p className="font-normal">
              This is how your project will look to others. Nothing is public
              until you publish.
            </p>
          </div>
          <Button
            type="button"
            variant="outline"
            onClick={onBackToEditing}
            disabled={publishForm.isPublishing}
            className="h-auto gap-2 rounded-md border-brand-garnet bg-white px-4 py-2 font-semibold text-brand-garnet"
          >
            <Pencil className="size-4" aria-hidden="true" />
            Back to editing
          </Button>
        </div>
      </div>

      <ProjectDetail
        project={{
          ...project,
          title: title.trim() ? title : "[Project title]",
          summary: summary.trim() ? summary : "[Summary]",
        }}
        isPreview
        isOwner={false}
        isSavingStatus={false}
        statusError={null}
        updatesEmptyState={
          <div className="flex h-full flex-col items-center justify-center gap-2 px-4 text-center text-brand-mahogany">
            <p className="text-sm font-semibold">No updates yet</p>
            <p className="max-w-xs text-xs leading-relaxed">
              Progress, decisions, problems and solutions you post after
              publishing will appear here.
            </p>
          </div>
        }
        resourcesEmptyState={
          <p className="mx-auto flex h-full max-w-40 items-center justify-center px-2 text-center text-xs leading-relaxed text-brand-mahogany">
            Files you add to this project will be listed here for download.
          </p>
        }
      />

      <footer className="sticky bottom-0 z-30 border-t border-[#d9c8bc] bg-white text-brand-mahogany">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-3 sm:px-8">
          {publishForm.error && (
            <p role="alert" className="w-full text-sm text-destructive">
              {publishForm.error}
            </p>
          )}

          <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
            <p className="text-sm font-semibold">
              {publishForm.canPublish
                ? "Ready to publish"
                : "Check required fields"}
            </p>
            <ul
              aria-label="Publishing checklist"
              className="flex flex-wrap gap-x-5 gap-y-2 text-xs"
            >
              {checklist.map(({ label, filled }) => (
                <li key={label} className="inline-flex items-center gap-1.5">
                  {filled ? (
                    <Check
                      className="size-4 text-green-700"
                      aria-hidden="true"
                    />
                  ) : (
                    <Circle
                      className="size-3 text-muted-foreground"
                      aria-hidden="true"
                    />
                  )}
                  {label}
                  <span className="sr-only">
                    {filled ? " filled" : " empty"}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          <div className="ml-auto flex gap-3">
            <Button
              type="button"
              variant="outline"
              onClick={onBackToEditing}
              disabled={publishForm.isPublishing}
              className="h-10 border-brand-garnet px-5 text-brand-garnet"
            >
              Close
            </Button>
            <Button
              type="submit"
              form={publishForm.id}
              name="intent"
              value="publish"
              disabled={publishForm.disabled || !publishForm.canPublish}
              className="h-10 px-6 font-semibold"
            >
              {publishForm.isPublishing ? "Publishing..." : "Publish"}
            </Button>
          </div>
        </div>
      </footer>
    </div>
  );
}
