// AI declaration: 50% or more AI-generated
import { Button } from "@/components/ui/Button";
import { ProfileAvatar } from "@/components/profile/ProfileAvatar";
import { ApiError } from "@/api/client";
import type { UpdateComment } from "@/api/models";
import {
  formatUpdateDateAbsolute,
  formatUpdateDateRelative,
} from "@/lib/update-form";
import { CircleAlert, MessageCircle } from "lucide-react";

interface UpdateCommentThreadProps {
  comments?: UpdateComment[];
  isEnabled: boolean;
  isPending: boolean;
  isFetching: boolean;
  isError: boolean;
  error: unknown;
  onRetry: () => void;
  projectMakerUsername: string;
  commentsDisabledMessage: string | null;
}

function loadErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 401) return "Your session expired. Log in again to view comments.";
    if (error.status === 403) return "You don't have permission to view comments on this update.";
    if (error.status === 404) return "This update is no longer available.";
    return `The server returned HTTP ${error.status}. Try again.`;
  }
  if (error instanceof TypeError) {
    return "Can't reach the server. Check your connection and try again.";
  }
  return "Something went wrong while loading comments. Try again.";
}

export function UpdateCommentThread({
  comments,
  isEnabled,
  isPending,
  isFetching,
  isError,
  error,
  onRetry,
  projectMakerUsername,
  commentsDisabledMessage,
}: UpdateCommentThreadProps) {
  if (!isEnabled && comments === undefined) return null;

  if (isPending) {
    return (
      <div
        role={isFetching ? "status" : undefined}
        aria-label={isFetching ? "Loading comments" : undefined}
        aria-hidden={!isFetching}
        className="space-y-3"
      >
        {[0, 1, 2].map((item) => (
          <div key={item} className="flex items-start gap-3" aria-hidden="true">
            <span className="size-8 shrink-0 rounded-full bg-comment-skeleton" />
            <div className="flex-1 space-y-2 pt-0.5">
              <span className="block h-3 w-36 rounded bg-comment-skeleton" />
              <span className="block h-3 w-full rounded bg-comment-skeleton" />
              <span className="block h-3 w-3/5 rounded bg-comment-skeleton" />
            </div>
          </div>
        ))}
        <p className="pt-1 text-xs text-comment-muted">Loading comments...</p>
      </div>
    );
  }

  if (isError && comments === undefined) {
    return (
      <div role="alert" className="flex min-h-48 flex-col items-center justify-center px-4 py-8 text-center">
        <span className="flex size-11 items-center justify-center rounded-full bg-destructive/10 text-lg font-bold text-destructive">
          <CircleAlert className="size-5" aria-hidden="true" />
        </span>
        <h4 className="mt-3 font-semibold text-brand-mahogany">We couldn't load comments</h4>
        <p className="mt-1 text-sm text-comment-muted">{loadErrorMessage(error)}</p>
        <Button
          type="button"
          variant="outline"
          size="sm"
          className="mt-2 border-brand-garnet text-brand-garnet hover:bg-brand-garnet/5"
          onClick={onRetry}
        >
          Try again
        </Button>
      </div>
    );
  }

  const refreshError = isError ? (
    <div
      role="alert"
      className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-destructive/30 bg-destructive/5 px-3 py-2 text-sm"
    >
      <span className="text-destructive">
        We couldn't refresh comments. Showing previously loaded comments.
      </span>
      <Button
        type="button"
        variant="outline"
        size="sm"
        className="border-brand-garnet text-brand-garnet hover:bg-brand-garnet/5"
        onClick={onRetry}
      >
        Try again
      </Button>
    </div>
  ) : null;

  if (!comments?.length) {
    return (
      <>
        {refreshError}
        <div className="flex min-h-40 flex-col items-center justify-center px-4 py-6 text-center">
          <span className="flex size-11 items-center justify-center rounded-full bg-comment-accent text-brand-mahogany">
            <MessageCircle className="size-5" aria-hidden="true" />
          </span>
          <h4 className="mt-3 font-semibold text-brand-mahogany">No comments yet</h4>
          <p className="mt-1 max-w-md text-sm text-comment-muted">
            {commentsDisabledMessage ??
              "Be the first to ask a question or share a tip about this update."}
          </p>
        </div>
      </>
    );
  }

  return (
    <>
      {refreshError}
      <ol className="space-y-4">
        {comments.map((comment) => (
          <CommentItem
            key={comment.id}
            comment={comment}
            projectMakerUsername={projectMakerUsername}
          />
        ))}
      </ol>
    </>
  );
}

function CommentItem({
  comment,
  projectMakerUsername,
  isReply = false,
}: {
  comment: UpdateComment;
  projectMakerUsername: string;
  isReply?: boolean;
}) {
  const isProjectMaker =
    comment.author.username.toLowerCase() === projectMakerUsername.toLowerCase();

  return (
    <li
      className={`flex items-start gap-3 rounded-lg ${
        isReply
          ? ""
          : comment.is_mine
            ? "border-l-[3px] border-brand-garnet bg-comment-surface px-3 py-2.5"
            : "px-3 py-2.5"
      }`}
    >
      <ProfileAvatar
        username={comment.author.username}
        src={comment.author.profile_picture_link}
        className="size-8 border-0 bg-comment-avatar text-xs font-semibold text-white"
        decorative
      />
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs">
          <span className="font-semibold text-brand-mahogany">
            {comment.author.username}
          </span>
          {comment.is_mine && (
            <span className="rounded-full bg-brand-garnet px-2 py-0.5 font-semibold text-white">
              You
            </span>
          )}
          {isProjectMaker && (
            <span className="rounded-full bg-comment-accent px-2 py-0.5 font-semibold text-brand-garnet">
              Maker
            </span>
          )}
          <time
            dateTime={comment.created_at}
            title={formatUpdateDateAbsolute(comment.created_at)}
            className="text-comment-muted"
          >
            {formatUpdateDateRelative(comment.created_at)}
          </time>
        </div>
        <p className="mt-1 whitespace-pre-wrap break-words text-sm leading-5 text-brand-mahogany">
          {comment.body}
        </p>
        {Boolean(comment.responses?.length) && (
          <ol
            aria-label={`Replies to ${comment.author.username}'s comment`}
            className="-ml-3 mt-4 space-y-3 border-l border-comment-border pl-3"
          >
            {comment.responses?.map((response) => (
              <CommentItem
                key={response.id}
                comment={response}
                projectMakerUsername={projectMakerUsername}
                isReply
              />
            ))}
          </ol>
        )}
      </div>
    </li>
  );
}
