// AI declaration: Below 50% AI-generated
import { CircleAlert, LoaderCircle } from "lucide-react";
import { useState, type ReactNode, type SubmitEvent } from "react";
import { Button } from "@/components/ui/Button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from "@/components/ui/Dialog";
import { Input } from "@/components/ui/Input";

export interface DeleteConfirmationDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  title: string;
  description: string;
  itemLabel?: string;
  itemName?: string;
  // When set, the user must type this exact text (trimmed, case-sensitive) before confirming.
  confirmText?: string;
  confirmInputLabel?: string;
  confirmLabel?: string;
  pendingLabel?: string;
  isPending?: boolean;
  error?: string | null;
  onConfirm: () => void;
  trigger?: ReactNode;
}

export function DeleteConfirmationDialog({
  open,
  onOpenChange,
  title,
  description,
  itemLabel,
  itemName,
  confirmText,
  confirmInputLabel = "Confirmation",
  confirmLabel = "Confirm",
  pendingLabel = "Deleting...",
  isPending = false,
  error,
  onConfirm,
  trigger,
}: DeleteConfirmationDialogProps) {
  const [typedConfirmation, setTypedConfirmation] = useState("");
  const [prevOpen, setPrevOpen] = useState(open);
  if (open !== prevOpen) {
    setPrevOpen(open);
    if (!open) setTypedConfirmation("");
  }

  const requiresTextConfirmation = confirmText !== undefined;
  const canConfirm = !requiresTextConfirmation || typedConfirmation.trim() === confirmText.trim();

  function handleOpenChange(next: boolean) {
    if (isPending) return;
    if (!next) setTypedConfirmation("");
    onOpenChange(next);
  }

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    event.stopPropagation();
    if (canConfirm && !isPending) onConfirm();
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      {trigger}
      <DialogContent
        showCloseButton={false}
        className="gap-0 rounded-2xl bg-background p-6 text-foreground sm:max-w-lg sm:p-8"
      >
        <DialogTitle className="text-3xl font-bold tracking-tight">{title}</DialogTitle>
        <form onSubmit={handleSubmit} className="mt-6">
          <DialogDescription className="text-base font-semibold text-foreground">
            {description}
          </DialogDescription>
          {itemName && (
            <p className="mt-3 text-sm text-muted-foreground">
              {itemLabel ? `${itemLabel}: ` : null}
              <span className="font-semibold text-foreground">{itemName}</span>
            </p>
          )}
          {requiresTextConfirmation && (
            <Input
              aria-label={confirmInputLabel}
              placeholder={confirmInputLabel}
              autoComplete="off"
              value={typedConfirmation}
              onChange={(event) => setTypedConfirmation(event.target.value)}
              disabled={isPending}
              className="mt-3"
            />
          )}
          {error && (
            <p
              role="alert"
              className="mt-4 flex items-center gap-2 rounded-lg border border-destructive/25 bg-destructive/5 px-3 py-2 text-sm text-destructive"
            >
              <CircleAlert className="size-4 shrink-0" aria-hidden="true" />
              {error}
            </p>
          )}
          <div className="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
            <DialogClose
              render={
                <Button
                  type="button"
                  variant="ghost"
                  disabled={isPending}
                  className="h-10 bg-border px-6 font-semibold hover:bg-input"
                />
              }
            >
              Cancel
            </DialogClose>
            <Button
              type="submit"
              disabled={!canConfirm || isPending}
              className="h-10 bg-brand-rust px-6 font-semibold text-white hover:bg-brand-rust/80"
            >
              {isPending ? (
                <>
                  <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
                  {pendingLabel}
                </>
              ) : (
                confirmLabel
              )}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
}
