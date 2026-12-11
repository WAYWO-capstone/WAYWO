// AI declaration: Below 50% AI-generated
import { FileText, Trash2 } from "lucide-react";
import { formatFileSize } from "@/lib/uploads/format";
import { fileExtension } from "@/lib/uploads/validate";
import type { ReactNode } from "react";

export interface FileRowProps {
  filename: string;
  label?: string;
  size: number;
  showExtension?: boolean;
  downloadUrl?: string | null;
  onDelete?: () => void;
  action?: ReactNode;
  error?: string;
}

export function FileRow({
  filename,
  label = filename,
  size,
  showExtension = false,
  downloadUrl,
  onDelete,
  action,
  error,
}: FileRowProps) {
  const ext = showExtension
    ? fileExtension(filename).replace(/^\./, "").toUpperCase()
    : "";
  const content = (
    <>
      <FileText
        className="size-4 shrink-0 text-brand-garnet"
        aria-hidden="true"
      />
      <p
        className="min-w-0 flex-1 truncate text-sm font-semibold text-foreground"
        title={filename}
      >
        {label}
      </p>
      {ext && (
        <span className="shrink-0 rounded bg-brand-garnet/10 px-1.5 py-0.5 text-[10px] font-semibold tracking-wide text-brand-garnet">
          {ext}
        </span>
      )}
      <span className="shrink-0 text-xs text-muted-foreground">
        {formatFileSize(size)}
      </span>
    </>
  );

  return (
    <li className="flex flex-wrap items-center gap-2 rounded-md border border-brand-clay bg-white px-3 py-2">
      {downloadUrl ? (
        <a
          href={downloadUrl}
          className="flex min-w-0 flex-1 items-center gap-2 hover:underline"
        >
          {content}
        </a>
      ) : (
        <div className="flex min-w-0 flex-1 items-center gap-2">{content}</div>
      )}
      {action}
      {onDelete && (
        <button
          type="button"
          onClick={onDelete}
          aria-label={`Delete ${label}`}
          className="inline-flex size-7 shrink-0 items-center justify-center rounded-md text-destructive transition hover:bg-destructive/10 focus-visible:outline-2 focus-visible:outline-ring"
        >
          <Trash2 className="size-4" aria-hidden="true" />
        </button>
      )}
      {error && (
        <p role="alert" className="w-full text-xs text-destructive">
          {error}
        </p>
      )}
    </li>
  );
}
