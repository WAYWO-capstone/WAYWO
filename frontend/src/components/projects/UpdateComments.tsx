// AI declaration: 50% or more AI-generated
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";
import { getUpdateComments } from "@/api/updates";
import type { ProjectStatus, UpdateComment } from "@/api/models";
import { UpdateCommentComposer } from "@/components/projects/UpdateCommentComposer";
import { UpdateCommentThread } from "@/components/projects/UpdateCommentThread";

interface UpdateCommentsProps {
  updateId: string;
  projectId: string;
  updateTitle: string;
  projectMakerUsername: string;
  projectStatus?: ProjectStatus;
  isOpen: boolean;
  onCommentCountChange: (count: number) => void;
}

function countComments(comments: UpdateComment[]): number {
  return comments.reduce(
    (total, comment) =>
      total + 1 + countComments(comment.responses ?? []),
    0,
  );
}

export function UpdateComments({
  updateId,
  projectId,
  updateTitle,
  projectMakerUsername,
  projectStatus,
  isOpen,
  onCommentCountChange,
}: UpdateCommentsProps) {
  const sectionRef = useRef<HTMLElement>(null);
  const [isNearViewport, setIsNearViewport] = useState(false);
  const queryClient = useQueryClient();
  const queryKey = ["update-comments", updateId] as const;
  const isCommentsEnabled =
    isOpen || isNearViewport || typeof IntersectionObserver === "undefined";
  const commentsQuery = useQuery({
    queryKey,
    queryFn: ({ signal }) => getUpdateComments(updateId, signal),
    enabled: isCommentsEnabled,
  });
  const commentsDisabledMessage =
    projectStatus === "DRAFT"
      ? "Comments are unavailable because this project is a draft. Publish it to let people comment."
      : projectStatus === "ARCHIVED"
        ? "Comments are unavailable because this project is archived."
        : null;

  useEffect(() => {
    const section = sectionRef.current;
    if (!section || typeof IntersectionObserver === "undefined") return;

    const scrollContainer = section.closest("[data-update-history-scroll-container]");
    const observationTarget = section.closest("article") ?? section;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setIsNearViewport(true);
          observer.disconnect();
        }
      },
      { root: scrollContainer, rootMargin: "200px 0px" },
    );
    observer.observe(observationTarget);
    return () => observer.disconnect();
  }, [updateId]);

  useEffect(() => {
    if (commentsQuery.data) {
      onCommentCountChange(countComments(commentsQuery.data));
    }
  }, [commentsQuery.data, onCommentCountChange]);

  async function handleCommentCreated(comment: UpdateComment) {
    await queryClient.cancelQueries({ queryKey, exact: true });
    const comments = queryClient.getQueryData<UpdateComment[]>(queryKey);
    if (comments === undefined) {
      await commentsQuery.refetch();
      return;
    }

    if (!comments.some((existingComment) => existingComment.id === comment.id)) {
      queryClient.setQueryData<UpdateComment[]>(queryKey, [...comments, comment]);
    }
  }

  return (
    <section
      ref={sectionRef}
      id={`comments-${updateId}`}
      aria-label={`Comments for ${updateTitle}`}
      hidden={!isOpen}
      className="mt-3 scroll-mt-4 space-y-4 border-t border-border pt-4"
    >
      <UpdateCommentThread
        comments={commentsQuery.data}
        isEnabled={isCommentsEnabled}
        isPending={commentsQuery.isPending}
        isFetching={commentsQuery.fetchStatus === "fetching"}
        isError={commentsQuery.isError}
        error={commentsQuery.error}
        onRetry={() => void commentsQuery.refetch()}
        projectMakerUsername={projectMakerUsername}
        commentsDisabledMessage={commentsDisabledMessage}
      />
      {commentsDisabledMessage ? (
        commentsQuery.data?.length || commentsQuery.isError ? (
          <p role="status" className="rounded-lg border border-comment-border bg-comment-surface px-3 py-2 text-sm text-comment-muted">
            {commentsDisabledMessage}
          </p>
        ) : null
      ) : (
        <UpdateCommentComposer
          updateId={updateId}
          projectId={projectId}
          onCommentCreated={handleCommentCreated}
        />
      )}
    </section>
  );
}
