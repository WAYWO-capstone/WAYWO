// AI declaration: Below 50% AI-generated
import { useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "@tanstack/react-router";
import { LoaderCircle } from "lucide-react";
import { useState, type SubmitEvent } from "react";
import { UpdateFormLayout } from "@/components/projects/UpdateFormLayout";
import { UpdateMediaAttachmentsPane } from "@/components/projects/UpdateMediaAttachments";
import { Button } from "@/components/ui/Button";
import { createProjectUpdate } from "@/api/updates";
import { useRestoreFocus } from "@/lib/project-form";
import {
  createUpdateRequestError,
  focusFirstInvalidField,
  validateUpdate,
  type NewUpdateFormValues,
} from "@/lib/update-form";

const EMPTY_UPDATE: NewUpdateFormValues = { title: "", body: "", type: null, references: [] };

export function CreateUpdateForm({ projectId }: { projectId: string }) {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [values, setValues] = useState(EMPTY_UPDATE);
  // Errors only show once the user has tried to post, then follow their edits.
  const [attempted, setAttempted] = useState(false);
  const [error, setError] = useState("");
  const [posting, setPosting] = useState(false);
  const [mediaUploadIds, setMediaUploadIds] = useState<string[]>([]);
  const [uploadingMedia, setUploadingMedia] = useState(false);
  const rememberFocus = useRestoreFocus(posting);
  const fieldErrors = attempted ? validateUpdate(values) : {};

  function change(next: Partial<NewUpdateFormValues>) {
    setValues({ ...values, ...next });
    setError("");
  }

  function backToProject() {
    return navigate({ to: "/view-project", search: { projectId } });
  }

  async function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (uploadingMedia) return;
    setError("");
    setAttempted(true);
    // TypeScript needs null check to ensure values.type is not null, even if redundant with validateUpdate check.
    if (focusFirstInvalidField(event.currentTarget, validateUpdate(values)) || !values.type) return;
    rememberFocus();
    setPosting(true);
    try {
      await createProjectUpdate(projectId, {
        title: values.title.trim(),
        body: values.body.trim(),
        type: values.type,
        references: values.references,
        ...(mediaUploadIds.length > 0 ? { media_upload_ids: mediaUploadIds } : {}),
      });
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["project-history", projectId] }),
        queryClient.invalidateQueries({
          queryKey: ["project-updates-for-references", projectId],
          refetchType: "none",
        }),
      ]);
      await backToProject();
    } catch (cause) {
      setError(createUpdateRequestError(cause instanceof Error ? cause : new Error("Request failed")));
      setPosting(false);
    }
  }

  return (
    <UpdateFormLayout
      projectId={projectId}
      heading="Add an update"
      values={values}
      fieldErrors={fieldErrors}
      busy={posting}
      error={error}
      onChange={change}
      onSubmit={(event) => void submit(event)}
      onCancel={() => void backToProject()}
      sidebar={
        <UpdateMediaAttachmentsPane
          projectId={projectId}
          onUploadedIdsChange={setMediaUploadIds}
          onBusyChange={setUploadingMedia}
        />
      }
      actions={
        <Button type="submit" disabled={posting || uploadingMedia} className="h-11 px-7 font-semibold">
          {posting ? <><LoaderCircle className="size-4 animate-spin" />Posting...</> : "Post update"}
        </Button>
      }
    />
  );
}
