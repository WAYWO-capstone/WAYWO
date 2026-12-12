// AI declaration: 50% or more AI-generated
import { useMutation } from "@tanstack/react-query";
import { Link } from "@tanstack/react-router";
import { CircleAlert, LoaderCircle, MessageCircle, Send } from "lucide-react";
import { useState, type FormEvent } from "react";
import { ApiError } from "@/api/client";
import { createUpdateComment, COMMENT_BODY_MAX_LENGTH } from "@/api/updates";
import type { UpdateComment } from "@/api/models";
import { Button } from "@/components/ui/Button";
import { ProfileAvatar } from "@/components/profile/ProfileAvatar";
import { useCurrentProfile, useIsAuthenticated } from "@/lib/auth";

interface UpdateCommentComposerProps {
  updateId: string;
  projectId: string;
  onCommentCreated: (comment: UpdateComment) => Promise<void>;
}

function characterCount(value: string): number {
  return Array.from(value).length;
}

function requestErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 400) return error.message;
    if (error.status === 401) return "Your session expired. Log in again to post.";
    if (error.status === 403) return error.message;
    if (error.status === 404) return "This update is no longer available.";
  }
  if (error instanceof TypeError) {
    return "Can't reach the server. Check your connection and try again.";
  }
  return "Your comment couldn't be posted. Your text is saved, so try again.";
}

export function UpdateCommentComposer({
  updateId,
  projectId,
  onCommentCreated,
}: UpdateCommentComposerProps) {
  const isAuthenticated = useIsAuthenticated();
  const { data: currentProfile } = useCurrentProfile();
  const [body, setBody] = useState("");
  const createMutation = useMutation({
    mutationFn: (commentBody: string) =>
      createUpdateComment(updateId, { body: commentBody }),
    onSuccess: async (comment) => {
      await onCommentCreated(comment);
      setBody("");
    },
  });

  function submitComment(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmedBody = body.trim();
    if (!trimmedBody || characterCount(trimmedBody) > COMMENT_BODY_MAX_LENGTH) return;
    createMutation.mutate(trimmedBody);
  }

  const trimmedBody = body.trim();
  const bodyLength = characterCount(trimmedBody);
  const isOverLimit = bodyLength > COMMENT_BODY_MAX_LENGTH;
  const hasSubmitError = createMutation.isError;
  const feedbackId = `comment-feedback-${updateId}`;
  const returnToProject = `/view-project?projectId=${encodeURIComponent(projectId)}&updateId=${encodeURIComponent(updateId)}`;

  if (!isAuthenticated) {
    return (
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-comment-border bg-comment-surface px-4 py-3">
        <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-comment-accent text-brand-mahogany">
          <MessageCircle className="size-4" aria-hidden="true" />
        </span>
        <div className="min-w-40 flex-1">
          <h4 className="text-sm font-bold text-brand-mahogany">Join the conversation</h4>
          <p className="text-xs leading-4 text-comment-muted">
            Log in or sign up to ask a question or share what you know.
          </p>
        </div>
        <div className="ml-auto flex items-center gap-2">
          <Link
            to="/login"
            search={{ redirect: returnToProject }}
            className="inline-flex h-9 items-center justify-center rounded-lg border border-brand-garnet bg-white px-4 text-sm font-semibold text-brand-garnet hover:bg-brand-garnet/5"
          >
            Log in
          </Link>
          <Link
            to="/register"
            search={{ redirect: returnToProject }}
            className="inline-flex h-9 items-center justify-center rounded-lg bg-brand-garnet px-4 text-sm font-semibold text-white hover:bg-brand-mahogany"
          >
            Sign up
          </Link>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={submitComment} className="flex items-start gap-3">
      <ProfileAvatar
        username={currentProfile?.username ?? "You"}
        src={currentProfile?.profile_picture_link}
        className="size-8 border-0 bg-comment-avatar text-xs font-semibold text-white"
        decorative
      />
      <div className="min-w-0 flex-1">
        <label htmlFor={`comment-${updateId}`} className="sr-only">
          Write a comment
        </label>
        <textarea
          id={`comment-${updateId}`}
          value={body}
          onChange={(event) => {
            if (createMutation.isError) createMutation.reset();
            setBody(event.target.value);
          }}
          rows={2}
          placeholder="Ask a question or share what you know..."
          aria-invalid={isOverLimit || hasSubmitError}
          aria-describedby={`comment-count-${updateId} ${feedbackId}`}
          className={`min-h-[72px] w-full resize-y rounded-lg border bg-white px-3 py-2.5 text-sm leading-5 text-brand-mahogany outline-none placeholder:text-comment-muted focus-visible:ring-2 focus-visible:ring-brand-garnet/20 ${
            isOverLimit || hasSubmitError
              ? "border-destructive focus-visible:border-destructive"
              : "border-comment-border focus-visible:border-brand-garnet"
          }`}
          disabled={createMutation.isPending}
        />
        <div className="mt-2 flex flex-wrap items-start justify-between gap-x-3 gap-y-2">
          <div className="min-w-0 flex-1">
            <span
              id={`comment-count-${updateId}`}
              className={`text-xs ${
                isOverLimit ? "font-semibold text-destructive" : "text-comment-muted"
              }`}
            >
              {bodyLength.toLocaleString("en-US")}/{COMMENT_BODY_MAX_LENGTH.toLocaleString("en-US")}
            </span>
            <p
              id={feedbackId}
              role={isOverLimit || hasSubmitError ? "alert" : undefined}
              className={`mt-1 text-xs ${
                isOverLimit || hasSubmitError ? "text-destructive" : "sr-only"
              }`}
            >
              {isOverLimit
                ? `Comments can be up to 2,000 characters. Remove ${(bodyLength - COMMENT_BODY_MAX_LENGTH).toLocaleString("en-US")} to post.`
                : hasSubmitError
                  ? requestErrorMessage(createMutation.error)
                  : ""}
            </p>
          </div>
          <Button
            type="submit"
            size="sm"
            disabled={createMutation.isPending || !trimmedBody || isOverLimit}
            className="min-w-28 rounded-lg bg-brand-garnet text-white hover:bg-brand-mahogany disabled:bg-comment-disabled disabled:text-white disabled:opacity-100"
          >
            {createMutation.isPending ? (
              <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
            ) : hasSubmitError ? (
              <CircleAlert className="size-4" aria-hidden="true" />
            ) : (
              <Send className="size-4" aria-hidden="true" />
            )}
            {createMutation.isPending
              ? "Posting..."
              : hasSubmitError
                ? "Try again"
                : "Post comment"}
          </Button>
        </div>
      </div>
    </form>
  );
}
