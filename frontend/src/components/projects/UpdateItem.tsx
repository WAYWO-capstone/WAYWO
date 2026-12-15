// AI declaration: Below 50% AI-generated
import type { ProjectStatus, ProjectUpdate } from "@/api/models";
import { DeleteUpdateDialog } from "@/components/projects/DeleteUpdateDialog";
import { scrollToUpdateInHistory } from "@/components/projects/update-history-scroll";
import { UPDATE_REFERENCE_REASON_LABELS } from "@/components/projects/update-reference-reasons";
import { UPDATE_TYPE_STYLES } from "@/components/projects/update-types";
import { UpdateComments } from "@/components/projects/UpdateComments";
import { formatFileSize } from "@/lib/uploads/format";
import { fileExtension, isImageType } from "@/lib/uploads/validate";
import {
  formatUpdateDateAbsolute,
  formatUpdateDateRelative,
  wasEdited,
} from "@/lib/update-form";
import { Link, useNavigate } from "@tanstack/react-router";
import { ChevronRight, FileText, Heart, MessageCircle, Pencil } from "lucide-react";
import { useState } from "react";

interface UpdateItemProps {
  update: ProjectUpdate;
  projectId?: string;
  canManage?: boolean;
  projectStatus?: ProjectStatus;
  commentsEnabled?: boolean;
  projectMakerUsername?: string;
}

export function UpdateItem({
  update,
  projectId,
  canManage = false,
  projectStatus,
  commentsEnabled = false,
  projectMakerUsername,
}: UpdateItemProps) {
  const [commentCount, setCommentCount] = useState<number | null>(null);
  const [areCommentsOpen, setAreCommentsOpen] = useState(false);
  const type = UPDATE_TYPE_STYLES[update.type];
  const navigate = useNavigate();
  const editSearch = { projectId: update.project_id, updateId: update.id };
  const editableClass = canManage
    ? "cursor-pointer rounded-sm hover:bg-brand-garnet/5"
    : "";

  // the owner can click the title or text to edit, unless they are selecting text
  function openEditor() {
    if (!canManage || window.getSelection()?.toString()) return;
    void navigate({ to: "/edit-update", search: editSearch });
  }

  return (
    <li className="relative pb-8 pl-8 last:pb-2">
      <span
        aria-hidden="true"
        className={`absolute top-1 left-[11px] size-4 -translate-x-1/2 rounded-full border border-brand-mahogany ${type.className}`}
      />

      <article
        id={`update-${update.id}`}
        tabIndex={-1}
        aria-labelledby={`update-${update.id}-title`}
        className="rounded-md transition-colors"
      >
        <div className="flex items-start gap-1">
          <h3
            id={`update-${update.id}-title`}
            onClick={canManage ? openEditor : undefined}
            className={`min-w-0 text-xl font-semibold text-brand-garnet ${editableClass}`}
          >
            {update.title}
          </h3>
          {canManage && (
            <Link
              to="/edit-update"
              search={editSearch}
              aria-label={`Edit ${update.title}`}
              title="Edit update"
              className="flex size-8 shrink-0 items-center justify-center rounded-full text-brand-mahogany outline-none hover:bg-muted focus-visible:ring-2 focus-visible:ring-ring"
            >
              <Pencil aria-hidden="true" className="size-4" />
            </Link>
          )}
        </div>

        <div className="mt-1 flex flex-wrap items-center gap-x-2.5 gap-y-1">
          <span className={`rounded-[7px] px-2.5 py-0.5 font-semibold text-brand-mahogany ${type.className}`}>
            {type.label}
          </span>
          <span className="text-brand-rust">
            {update.author.username} ·{" "}
            <time
              title={formatUpdateDateAbsolute(update.created_at)}
              dateTime={update.created_at}
            >
              {formatUpdateDateRelative(update.created_at)}
            </time>
          </span>
          {!update.public && (
            <span className="rounded-full border border-border px-2 py-0.5 text-xs text-muted-foreground">Private</span>
          )}
        </div>

        {update.body && (
          <p
            onClick={canManage ? openEditor : undefined}
            className={`mt-1.5 text-sm leading-6 whitespace-pre-wrap text-foreground ${editableClass}`}
          >
            {update.body}
          </p>
        )}

        <UpdateReferenceLinks update={update} projectId={projectId} />

        <UpdateMediaGallery media={update.media ?? []} />

        <div className="mt-3.5 flex items-center gap-7 text-sm font-semibold text-brand-mahogany">
          <span className="flex items-center gap-1.5">
            <Heart className="size-[22px] text-brand-garnet" strokeWidth={2.5} aria-hidden="true" />
            Likes
          </span>
          {commentsEnabled ? (
            <button
              type="button"
              aria-label={`${areCommentsOpen ? "Hide" : "Show"} comments on ${update.title}${
                commentCount === null
                  ? ""
                  : `, ${commentCount} ${commentCount === 1 ? "comment" : "comments"}`
              }`}
              aria-expanded={areCommentsOpen}
              aria-controls={`comments-${update.id}`}
              onClick={() => setAreCommentsOpen((isOpen) => !isOpen)}
              className="flex items-center gap-1.5 hover:text-brand-rust"
            >
              <MessageCircle className="size-[22px]" aria-hidden="true" />
              <span className="underline decoration-1 underline-offset-[3px]">
                Comments{commentCount === null ? "" : ` (${commentCount})`}
              </span>
              <ChevronRight
                className={`-ml-1 size-4 transition-transform ${areCommentsOpen ? "rotate-90" : ""}`}
                aria-hidden="true"
              />
            </button>
          ) : (
            <span className="flex items-center gap-1.5">
              <MessageCircle className="size-[22px]" aria-hidden="true" />
              <span className="underline decoration-1 underline-offset-[3px]">Comments</span>
              <ChevronRight className="-ml-1 size-4" aria-hidden="true" />
            </span>
          )}
        </div>

        {commentsEnabled && (
          <UpdateComments
            updateId={update.id}
            projectId={update.project_id}
            updateTitle={update.title}
            projectMakerUsername={projectMakerUsername ?? ""}
            projectStatus={projectStatus}
            isOpen={areCommentsOpen}
            onCommentCountChange={setCommentCount}
          />
        )}

        <div className="mt-3.5 flex flex-wrap items-center justify-between gap-3 border-t border-border pt-2.5">
          <div className="text-xs leading-5 text-brand-mahogany">
            <p title={formatUpdateDateAbsolute(update.created_at)}>
              Posted {formatUpdateDateRelative(update.created_at)}
            </p>
            {wasEdited(update) && (
              <p title={formatUpdateDateAbsolute(update.updated_at)}>
                Edited {formatUpdateDateRelative(update.updated_at)}
              </p>
            )}
          </div>
          {canManage && <DeleteUpdateDialog update={update} />}
        </div>
      </article>
    </li>
  );
}

function UpdateMediaGallery({ media }: { media: ProjectUpdate["media"] }) {
  if (!media?.length) return null;

  const images = media.filter((item) => isImageType(item.mime_type, item.filename));
  const videos = media.filter((item) => item.mime_type.startsWith("video/"));
  const files = media.filter(
    (item) =>
      !isImageType(item.mime_type, item.filename) &&
      !item.mime_type.startsWith("video/"),
  );

  return (
    <div className="mt-3 space-y-3">
      {images.length > 0 && (
        <ul aria-label="Update pictures" className="flex flex-wrap gap-3">
          {images.map((item) => {
            const imageUrl = item.preview_url ?? item.display_url;
            return (
              <li key={item.id}>
                {imageUrl ? (
                  <a
                    href={item.display_url ?? imageUrl}
                    target="_blank"
                    rel="noreferrer"
                    aria-label={`Open image ${item.filename}`}
                    className="block overflow-hidden rounded-xl border border-brand-clay bg-brand-clay/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                  >
                    <img
                      src={imageUrl}
                      alt={item.filename}
                      loading="lazy"
                      className="h-28 w-32 object-cover sm:h-36 sm:w-44"
                    />
                  </a>
                ) : (
                  <div className="flex h-28 w-32 items-center justify-center rounded-xl border bg-muted text-xs text-muted-foreground sm:h-36 sm:w-44">
                    Image unavailable
                  </div>
                )}
                <p className="mt-1 max-w-44 truncate text-xs text-muted-foreground" title={item.filename}>
                  {item.filename}
                </p>
              </li>
            );
          })}
        </ul>
      )}

      {videos.map((item) =>
        item.display_url ? (
          <figure key={item.id} className="max-w-xl">
            <video
              controls
              preload="metadata"
              src={item.display_url}
              aria-label={item.filename}
              className="max-h-96 w-full rounded-xl border bg-black"
            />
            <figcaption className="mt-1 truncate text-xs text-muted-foreground" title={item.filename}>
              {item.filename}
            </figcaption>
          </figure>
        ) : null,
      )}

      {files.length > 0 && (
        <ul aria-label="Update files" className="flex flex-wrap gap-2">
          {files.map((item) => {
            const ext = fileExtension(item.filename).replace(/^\./, "").toUpperCase();
            const content = (
              <>
                <FileText className="size-4 shrink-0" aria-hidden="true" />
                <span className="max-w-56 truncate font-medium">{item.filename}</span>
                {ext && <span className="text-[10px] font-semibold">{ext}</span>}
                <span className="text-xs opacity-75">{formatFileSize(item.size)}</span>
              </>
            );
            return (
              <li key={item.id}>
                {item.download_url ? (
                  <a
                    href={item.download_url}
                    className="inline-flex max-w-full items-center gap-2 rounded-lg border border-brand-clay bg-white px-3 py-2 text-sm text-brand-garnet hover:bg-brand-clay/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                  >
                    {content}
                  </a>
                ) : (
                  <span className="inline-flex max-w-full items-center gap-2 rounded-lg border border-brand-clay bg-white px-3 py-2 text-sm text-brand-garnet">
                    {content}
                  </span>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export function UpdateTimeline({
  updates,
  projectId,
  canManage = false,
  projectStatus,
  commentsEnabled = false,
  projectMakerUsername,
}: {
  updates: ProjectUpdate[];
  projectId?: string;
  canManage?: boolean;
  projectStatus?: ProjectStatus;
  commentsEnabled?: boolean;
  projectMakerUsername?: string;
}) {
  return (
    <div className="relative">
      <span aria-hidden="true" className="absolute top-3 bottom-0 left-[11px] w-px -translate-x-1/2 bg-brand-rust" />
      <ol className="relative">
        {updates.map((update) => (
          <UpdateItem
            key={update.id}
            update={update}
            projectId={projectId}
            canManage={canManage}
            projectStatus={projectStatus}
            commentsEnabled={commentsEnabled}
            projectMakerUsername={projectMakerUsername}
          />
        ))}
      </ol>
    </div>
  );
}

function UpdateReferenceLinks({
  update,
  projectId,
}: {
  update: ProjectUpdate;
  projectId?: string;
}) {
  const references = [
    ...(update.outgoing_references ?? []).map((reference) => ({
      ...reference,
      direction: "outgoing" as const,
    })),
    ...(update.incoming_references ?? []).map((reference) => ({
      ...reference,
      direction: "incoming" as const,
    })),
  ];

  if (references.length === 0) return null;

  return (
    <div className="mt-3 text-sm">
      <ul className="flex flex-wrap gap-2">
        {references.map((reference) => {
          const reason = UPDATE_REFERENCE_REASON_LABELS[reference.reason];
          const type = UPDATE_TYPE_STYLES[reference.type];
          const content = (
            <>
              <span>{reason}</span>
              <span className="max-w-56 truncate font-semibold text-brand-garnet">
                {reference.title}
              </span>
              <span
                className={`rounded-[7px] px-1.5 py-0.5 text-xs font-semibold text-brand-mahogany ${type.className}`}
              >
                {type.label}
              </span>
            </>
          );
          const className =
            "inline-flex max-w-full items-center gap-1.5 rounded-full border border-brand-garnet px-2.5 py-1 leading-5 text-brand-mahogany hover:bg-brand-garnet/5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring";
          const key = `${reference.direction}-${reference.linked_update_id}`;
          const accessibleLabel = `${reason} ${reference.title} ${type.label}`;

          return (
            <li key={key}>
              {projectId ? (
                <Link
                  to="/view-project"
                  search={{
                    projectId,
                    updateId: reference.linked_update_id,
                  }}
                  resetScroll={false}
                  onClick={(event) => {
                    if (
                      new URLSearchParams(window.location.search).get("updateId") ===
                        reference.linked_update_id &&
                      scrollToUpdateInHistory(reference.linked_update_id)
                    ) {
                      event.preventDefault();
                    }
                  }}
                  aria-label={accessibleLabel}
                  className={className}
                >
                  {content}
                </Link>
              ) : (
                <span className={className}>
                  {content}
                </span>
              )}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
