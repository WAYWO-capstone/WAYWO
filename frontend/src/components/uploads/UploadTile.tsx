// AI declaration: Below 50% AI-generated
import { FileText, Image as ImageIcon, Minus, RotateCw, X } from "lucide-react";
import { formatFileSize } from "@/lib/uploads/format";
import { progressPercent } from "@/lib/uploads/progress";
import type { UploadItem, UploadStatus } from "@/lib/uploads/types";
import { fileExtension, isImageType } from "@/lib/uploads/validate";
import { cn } from "@/lib/utils";

const STATUS_LABELS: Record<Exclude<UploadStatus, "done">, string> = {
  queued: "Waiting...",
  uploading: "Uploading...",
  completing: "Checking...",
  processing: "Processing...",
  attaching: "Adding...",
  error: "Failed",
};

//Renders the thumbnail of the image
function TilePreview({
  filename,
  mimeType,
  previewUrl,
  dimmed = false,
}: {
  filename: string;
  mimeType: string;
  previewUrl?: string | null;
  dimmed?: boolean;
}) {
  const isImage = isImageType(mimeType, filename);
  const ext = fileExtension(filename).replace(/^\./, "").toUpperCase();

  return (
    <div
      className={cn(
        "relative flex aspect-square w-full items-center justify-center overflow-hidden rounded-xl border",
        previewUrl
          ? "border-brand-clay bg-brand-clay/20"
          : isImage
            ? "border-brand-clay/60 bg-brand-clay/35 text-brand-mahogany/70"
            : "border-brand-clay bg-white text-brand-garnet",
        dimmed && "opacity-75",
      )}
    >
      {previewUrl ? (
        <img src={previewUrl} alt={filename} className="size-full object-cover" />
      ) : isImage ? (
        <ImageIcon className="size-9" aria-hidden="true" />
      ) : (
        <div className="flex flex-col items-center gap-1 px-2">
          <FileText className="size-7" aria-hidden="true" />
          {ext && (
            <span className="rounded bg-brand-garnet/10 px-1.5 py-0.5 text-[10px] font-semibold tracking-wide text-brand-garnet">
              {ext}
            </span>
          )}
        </div>
      )}
    </div>
  );
}

// Renders a saved media tile with its preview, metadata, and optional delete button.
interface MediaTileProps {
  filename: string;
  mimeType: string;
  size: number;
  previewUrl?: string | null;
  onDelete?: () => void;
  className?: string;
}

export function MediaTile({ filename, mimeType, size, previewUrl, onDelete, className }: MediaTileProps) {
  return (
    <li className={cn("w-28 shrink-0", className)}>
      <div className="relative">
        <TilePreview filename={filename} mimeType={mimeType} previewUrl={previewUrl} />
        {onDelete && (
          <button
            type="button"
            onClick={onDelete}
            aria-label={`Delete ${filename}`}
            className="absolute -top-1.5 -right-1.5 flex size-5 items-center justify-center rounded-full border border-destructive bg-white text-destructive shadow-xs transition hover:bg-destructive hover:text-white focus-visible:outline-2 focus-visible:outline-ring"
          >
            <Minus className="size-3 stroke-[2.5]" aria-hidden="true" />
          </button>
        )}
      </div>
      <p className="mt-1.5 truncate text-xs font-medium text-foreground" title={filename}>
        {filename}
      </p>
      <p className="text-[11px] text-muted-foreground">{formatFileSize(size)}</p>
    </li>
  );
}

interface UploadTileProps {
  item: UploadItem;
  previewUrl?: string | null;
  onRetry: (id: string) => void;
  onRemove: (id: string) => void;
  className?: string;
}

export function UploadTile({ item, previewUrl, onRetry, onRemove, className }: UploadTileProps) {
  const percent = progressPercent(item);
  const failed = item.status === "error";
  const done = item.status === "done";
  const cancellable = item.status === "queued" || item.status === "uploading";
  const name = item.file.name;

  return (
    <li className={cn("w-28 shrink-0", className)}>
      <div className="relative">
        <TilePreview
          filename={name}
          mimeType={item.file.type}
          previewUrl={previewUrl}
          dimmed={!done}
        />
        {(cancellable || failed) && (
          <button
            type="button"
            onClick={() => onRemove(item.id)}
            aria-label={cancellable ? `Cancel upload of ${name}` : `Dismiss ${name}`}
            className="absolute -top-1.5 -right-1.5 flex size-5 items-center justify-center rounded-full border border-destructive bg-white text-destructive shadow-xs transition hover:bg-destructive hover:text-white focus-visible:outline-2 focus-visible:outline-ring"
          >
            <X className="size-3" aria-hidden="true" />
          </button>
        )}
      </div>

      {!done && (
        <div
          role="progressbar"
          aria-label={`${name} upload progress`}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={percent}
          className="mt-1.5 h-1 overflow-hidden rounded-full bg-border"
        >
          <div
            className={cn(
              "h-full rounded-full transition-[width] duration-300",
              failed ? "bg-destructive" : "bg-brand-garnet",
              item.status === "processing" && "animate-pulse",
            )}
            style={{ width: `${percent}%` }}
          />
        </div>
      )}

      <p className="mt-1 truncate text-xs font-medium text-foreground" title={name}>
        {name}
      </p>

      {item.status !== "done" && (
        <div className="flex items-center justify-between gap-1">
          <span className={cn("truncate text-[11px] font-medium", failed ? "text-destructive" : "text-brand-garnet")}>
            {STATUS_LABELS[item.status]}
          </span>
          {failed && (
            <button
              type="button"
              onClick={() => onRetry(item.id)}
              className="inline-flex shrink-0 items-center gap-0.5 text-[11px] font-semibold text-brand-garnet hover:text-brand-rust"
            >
              <RotateCw className="size-3" aria-hidden="true" />
              Retry
            </button>
          )}
        </div>
      )}

      {item.error && (
        <p role="alert" className="mt-0.5 text-[11px] leading-tight text-destructive">
          {item.error}
        </p>
      )}
    </li>
  );
}
