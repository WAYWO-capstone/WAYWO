import { useQuery } from "@tanstack/react-query";
import { CircleAlert, Images, LoaderCircle } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import type { UpdateMedia } from "@/api/models";
import { getUpdateMedia } from "@/api/updates";
import { DeleteConfirmationDialog } from "@/components/ui/delete-confirmation-dialog";
import { FileRow } from "@/components/uploads/file-row";
import { UploadDropzone } from "@/components/uploads/upload-dropzone";
import { UploadRow } from "@/components/uploads/upload-row";
import { MediaTile, UploadTile } from "@/components/uploads/upload-tile";
import { useUploadConfig } from "@/lib/uploads/use-upload-config";
import { useUploadManager } from "@/lib/uploads/use-upload-manager";
import { acceptFor, isImageType, splitFiles } from "@/lib/uploads/validate";

const MAX_UPDATE_MEDIA = 20;

export const updateMediaKey = (projectId: string, updateId: string) => [
  "project-update-media",
  projectId,
  updateId,
];

interface MediaListItem {
  id: string;
  filename: string;
  mimeType: string;
  size: number;
  previewUrl?: string | null;
  downloadUrl?: string | null;
  source: "persisted" | "staged";
}

function createPreviewUrl(file: File): string | null {
  if (!isImageType(file.type, file.name) || typeof URL.createObjectURL !== "function") {
    return null;
  }
  return URL.createObjectURL(file);
}

interface PendingDelete {
  item: MediaListItem;
  isPicture: boolean;
}

export interface CommittedMediaSave {
  uploadIds: string[];
  deletedMediaIds?: string[];
  media: UpdateMedia[];
}

interface UpdateMediaAttachmentsPaneProps {
  projectId: string;
  // Provided on the edit form; omitted on the create form until the update is posted.
  updateId?: string;
  initialMedia?: UpdateMedia[];
  // Set by the parent form after saving staged uploads/deletions so they are cleared from
  // local state and local image previews are preserved on the saved items.
  committedSave?: CommittedMediaSave | null;
  onUploadedIdsChange?: (uploadIds: string[]) => void;
  onDeletedMediaIdsChange?: (mediaIds: string[]) => void;
  onBusyChange?: (busy: boolean) => void;
}

export function UpdateMediaAttachmentsPane({
  projectId,
  updateId,
  initialMedia,
  committedSave,
  onUploadedIdsChange,
  onDeletedMediaIdsChange,
  onBusyChange,
}: UpdateMediaAttachmentsPaneProps) {
  const config = useUploadConfig();
  const [errors, setErrors] = useState<string[]>([]);
  const [filePreviews, setFilePreviews] = useState<Map<File, string>>(() => new Map());
  const [savedPreviews, setSavedPreviews] = useState<Record<string, string>>({});
  const [deletedMediaIds, setDeletedMediaIds] = useState<string[]>([]);
  const [pendingDelete, setPendingDelete] = useState<PendingDelete | null>(null);
  const objectUrlsRef = useRef<Map<File, string>>(new Map());
  const picturesScrollRef = useRef<HTMLDivElement>(null);
  const lastCommittedRef = useRef<CommittedMediaSave | null>(null);
  const rules = config.data?.UPDATE_MEDIA;

  const mediaQuery = useQuery({
    queryKey: updateId ? updateMediaKey(projectId, updateId) : ["project-update-media", "new"],
    queryFn: () => getUpdateMedia(projectId, updateId!),
    enabled: Boolean(updateId),
    initialData: initialMedia,
  });

  const uploads = useUploadManager();

  // Revoke object URLs when the component unmounts.
  useEffect(() => {
    const urls = objectUrlsRef.current;
    return () => {
      if (typeof URL.revokeObjectURL === "function") {
        for (const url of urls.values()) URL.revokeObjectURL(url);
      }
      urls.clear();
    };
  }, []);

  const stagedDone = useMemo(
    () => uploads.items.filter((item) => item.status === "done" && item.uploadId !== null),
    [uploads.items],
  );

  // When the parent form commits staged media changes, carry local previews over to newly
  // persisted UpdateMedia items, clear committed uploads, and clear committed deletions.
  useEffect(() => {
    if (!committedSave || committedSave === lastCommittedRef.current) return;
    lastCommittedRef.current = committedSave;
    const { uploadIds: committedIds, deletedMediaIds: committedDeletedIds = [], media } = committedSave;

    const nextPreviews: Record<string, string> = {};
    if (committedIds.length > 0) {
      const stagedByUploadId = new Map(
        stagedDone.map((item) => [item.uploadId!, item]),
      );
      const newlyPersisted = media.slice(-committedIds.length);
      for (let i = 0; i < committedIds.length; i++) {
        const staged = stagedByUploadId.get(committedIds[i]);
        const persisted = newlyPersisted[i];
        if (!staged || !persisted) continue;
        const preview = objectUrlsRef.current.get(staged.file);
        if (preview) nextPreviews[persisted.id] = preview;
      }
    }

    if (committedDeletedIds.length > 0 || Object.keys(nextPreviews).length > 0) {
      setSavedPreviews((current) => {
        const next = { ...current, ...nextPreviews };
        for (const deletedId of committedDeletedIds) {
          delete next[deletedId];
        }
        return next;
      });
    }

    if (committedDeletedIds.length > 0) {
      const deletedSet = new Set(committedDeletedIds);
      setDeletedMediaIds((current) => current.filter((id) => !deletedSet.has(id)));
    }

    if (committedIds.length > 0) {
      uploads.clearCompleted(committedIds);
    }
  }, [committedSave, stagedDone, uploads]);

  const uploadedIds = useMemo(
    () => stagedDone.map((item) => item.uploadId!),
    [stagedDone],
  );

  useEffect(() => {
    onUploadedIdsChange?.(uploadedIds);
  }, [onUploadedIdsChange, uploadedIds]);

  useEffect(() => {
    onDeletedMediaIdsChange?.(deletedMediaIds);
  }, [deletedMediaIds, onDeletedMediaIdsChange]);

  useEffect(() => {
    onBusyChange?.(uploads.isBusy);
  }, [onBusyChange, uploads.isBusy]);

  const persistedItems: MediaListItem[] = useMemo(() => {
    if (!updateId) return [];
    const items = Array.isArray(mediaQuery.data) ? mediaQuery.data : [];
    const deletedSet = new Set(deletedMediaIds);
    return items
      .filter((media) => !deletedSet.has(media.id))
      .map((media) => ({
        id: media.id,
        filename: media.filename,
        mimeType: media.mime_type,
        size: media.size,
        previewUrl: savedPreviews[media.id] ?? media.preview_url ?? null,
        downloadUrl: media.download_url,
        source: "persisted" as const,
      }));
  }, [deletedMediaIds, mediaQuery.data, savedPreviews, updateId]);

  const stagedItems: MediaListItem[] = useMemo(
    () =>
      stagedDone.map((item) => ({
        id: item.id,
        filename: item.file.name,
        mimeType: item.file.type,
        size: item.totalBytes,
        previewUrl: filePreviews.get(item.file) ?? null,
        source: "staged" as const,
      })),
    [filePreviews, stagedDone],
  );

  const savedItems: MediaListItem[] = useMemo(
    () => [...persistedItems, ...stagedItems],
    [persistedItems, stagedItems],
  );

  const inProgress = uploads.items.filter((item) => item.status !== "done");
  const activeCount = uploads.items.filter((item) => item.status !== "error" && item.status !== "done").length;

  const savedPictures = savedItems.filter((item) => isImageType(item.mimeType, item.filename));
  const savedFiles = savedItems.filter((item) => !isImageType(item.mimeType, item.filename));
  const uploadingPictures = inProgress.filter((item) => isImageType(item.file.type, item.file.name));
  const uploadingFiles = inProgress.filter((item) => !isImageType(item.file.type, item.file.name));

  const totalPictures = savedPictures.length + uploadingPictures.length;
  const prevPictureCountRef = useRef(totalPictures);

  useEffect(() => {
    if (totalPictures > prevPictureCountRef.current) {
      const container = picturesScrollRef.current;
      if (container) {
        if (typeof container.scrollTo === "function") {
          container.scrollTo({ left: container.scrollWidth, behavior: "smooth" });
        } else {
          container.scrollLeft = container.scrollWidth;
        }
      }
    }
    prevPictureCountRef.current = totalPictures;
  }, [totalPictures]);

  const onFiles = (files: File[]) => {
    if (!rules) return;
    const { valid, errors: rejected } = splitFiles(files, rules);

    const remaining = MAX_UPDATE_MEDIA - (persistedItems.length + stagedDone.length + activeCount);
    if (valid.length > remaining) {
      setErrors([
        ...rejected,
        `You can attach up to ${MAX_UPDATE_MEDIA} files to an update.`,
      ]);
      return;
    }

    setErrors(rejected);
    if (valid.length > 0) {
      const nextPreviews = new Map(filePreviews);
      let addedPreview = false;
      for (const file of valid) {
        if (!objectUrlsRef.current.has(file)) {
          const url = createPreviewUrl(file);
          if (url) {
            objectUrlsRef.current.set(file, url);
            nextPreviews.set(file, url);
            addedPreview = true;
          }
        }
      }
      if (addedPreview) setFilePreviews(nextPreviews);
      uploads.add("UPDATE_MEDIA", valid);
    }
  };

  const handleRetry = (id: string) => {
    if (persistedItems.length + stagedDone.length + activeCount >= MAX_UPDATE_MEDIA) {
      setErrors([`You can attach up to ${MAX_UPDATE_MEDIA} files to an update.`]);
      return;
    }
    uploads.retry(id);
  };

  const count = savedItems.length;
  const hasPictures = savedPictures.length > 0 || uploadingPictures.length > 0;
  const hasFiles = savedFiles.length > 0 || uploadingFiles.length > 0;
  const mediaLoadError = updateId && mediaQuery.isError ? "Could not load attachments. Try again later." : null;
  const visibleErrors = [
    ...(config.isError ? ["Uploads are unavailable right now. Try again later."] : errors),
    ...(mediaLoadError && hasPictures ? [mediaLoadError] : []),
  ];

  return (
    <section
      aria-labelledby="update-attachments-heading"
      className="flex max-h-[min(26rem,calc(100vh-12rem))] flex-col self-start rounded-xl border bg-card p-5"
    >
      <div className="flex shrink-0 items-center justify-between gap-3">
        <h2 id="update-attachments-heading" className="text-sm font-semibold">
          Attachments
        </h2>
        {count > 0 && (
          <span
            aria-label={`${count} ${count === 1 ? "attachment" : "attachments"}`}
            className="rounded-full bg-brand-garnet/10 px-2.5 py-0.5 text-xs font-medium text-brand-garnet"
          >
            {count} {count === 1 ? "file" : "files"}
          </span>
        )}
      </div>

      <div className="mt-3 flex shrink-0 flex-col gap-3 sm:flex-row sm:items-start">
        <div
          ref={picturesScrollRef}
          role="region"
          tabIndex={0}
          aria-label="Attached pictures"
          className="min-w-0 flex-1 overflow-x-auto pb-2 focus-visible:outline-2 focus-visible:outline-ring"
        >
          {updateId && mediaQuery.isPending ? (
            <p className="flex items-center gap-2 py-6 text-sm text-muted-foreground">
              <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
              Loading attachments...
            </p>
          ) : mediaLoadError && !hasPictures ? (
            <p role="alert" className="flex items-center gap-2 py-6 text-sm text-destructive">
              <CircleAlert className="size-4 shrink-0" aria-hidden="true" />
              {mediaLoadError}
            </p>
          ) : hasPictures ? (
            <ul aria-label="Attached pictures" className="flex flex-nowrap gap-3 pt-1.5 pr-1.5">
              {savedPictures.map((item) => (
                <MediaTile
                  key={item.id}
                  filename={item.filename}
                  mimeType={item.mimeType}
                  size={item.size}
                  previewUrl={item.previewUrl}
                  onDelete={() => setPendingDelete({ item, isPicture: true })}
                />
              ))}
              {uploadingPictures.map((item) => (
                <UploadTile
                  key={item.id}
                  item={item}
                  previewUrl={filePreviews.get(item.file) ?? null}
                  onRetry={handleRetry}
                  onRemove={uploads.remove}
                />
              ))}
            </ul>
          ) : (
            <div className="mt-1.5 flex h-28 flex-col items-center justify-center rounded-xl border border-dashed border-border/70 px-4 text-center text-xs text-muted-foreground">
              <p className="font-medium text-foreground/80">No pictures yet</p>
              <p className="mt-1">Upload images to showcase your progress.</p>
            </div>
          )}
        </div>

        <UploadDropzone
          className="mt-1.5 w-full shrink-0 sm:w-28"
          icon={<Images className="size-4" />}
          label="Drop files"
          size="tile"
          onFiles={onFiles}
          accept={rules ? acceptFor(rules) : undefined}
          disabled={!rules}
          busy={config.isPending}
        />
      </div>

     {/*File section of the attachment pane*/}
      {hasFiles && (
        <div className="mt-4 flex min-h-0 flex-1 flex-col border-t pt-4">
          <h3 className="shrink-0 text-xs font-semibold text-muted-foreground">Files</h3>
          <div
            role="region"
            tabIndex={0}
            aria-label="Attached files"
            className="mt-2 min-h-0 flex-1 overflow-y-auto pr-1 focus-visible:outline-2 focus-visible:outline-ring"
          >
            <ul aria-label="Attached files" className="space-y-2">
              {savedFiles.map((item) => (
                <FileRow
                  key={item.id}
                  filename={item.filename}
                  size={item.size}
                  showExtension
                  downloadUrl={item.downloadUrl}
                  onDelete={() => setPendingDelete({ item, isPicture: false })}
                />
              ))}
              {uploadingFiles.map((item) => (
                <UploadRow
                  key={item.id}
                  item={item}
                  onRetry={handleRetry}
                  onRemove={uploads.remove}
                />
              ))}
            </ul>
          </div>
        </div>
      )}

      <div aria-live="polite" className="shrink-0">
        {visibleErrors.length > 0 && (
          <ul className="mt-3 space-y-1 text-xs text-destructive">
            {visibleErrors.map((error) => (
              <li key={error}>{error}</li>
            ))}
          </ul>
        )}
      </div>

      <DeleteConfirmationDialog
        open={pendingDelete !== null}
        onOpenChange={(open) => {
          if (!open) setPendingDelete(null);
        }}
        title={pendingDelete?.isPicture ? "Delete picture" : "Delete file"}
        description={
          pendingDelete?.item.source === "persisted"
            ? pendingDelete.isPicture
              ? "Are you sure you want to delete this picture? It will be permanently deleted when you save your changes."
              : "Are you sure you want to delete this file? It will be permanently deleted when you save your changes."
            : pendingDelete?.isPicture
              ? "Are you sure you want to remove this picture?"
              : "Are you sure you want to remove this file?"
        }
        itemLabel={pendingDelete?.isPicture ? "Picture" : "File"}
        itemName={pendingDelete?.item.filename}
        onConfirm={() => {
          if (!pendingDelete) return;
          if (pendingDelete.item.source === "persisted") {
            const mediaId = pendingDelete.item.id;
            setDeletedMediaIds((current) =>
              current.includes(mediaId) ? current : [...current, mediaId],
            );
          } else {
            uploads.remove(pendingDelete.item.id);
          }
          setPendingDelete(null);
        }}
      />
    </section>
  );
}
