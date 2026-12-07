// AI declaration: Below 50% AI-generated
import { LoaderCircle } from "lucide-react";
import { Button } from "@/components/ui/Button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from "@/components/ui/Dialog";

interface ProjectArchiveDialogProps {
  open: boolean;
  isSaving: boolean;
  error: string | null;
  onOpenChange: (open: boolean) => void;
  onConfirm: () => Promise<void>;
}

export function ProjectArchiveDialog({
  open,
  isSaving,
  error,
  onOpenChange,
  onConfirm,
}: ProjectArchiveDialogProps) {
  async function confirm() {
    try {
      await onConfirm();
      onOpenChange(false);
    } catch {
      // The parent exposes the request error in the dialog.
    }
  }

  return (
    <Dialog open={open} onOpenChange={(next) => !isSaving && onOpenChange(next)}>
      <DialogContent showCloseButton={false} className="gap-0 rounded-2xl p-6 sm:max-w-lg sm:p-8">
        <DialogTitle className="text-2xl font-bold">Archive this project?</DialogTitle>
        <DialogDescription className="mt-3 text-base">
          This project will be removed from public view immediately. You can restore it later.
        </DialogDescription>
        {error && <p role="alert" className="mt-4 text-sm text-destructive">{error}</p>}
        <div className="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <DialogClose render={<Button type="button" variant="ghost" disabled={isSaving}>Cancel</Button>} />
          <Button
            type="button"
            disabled={isSaving}
            onClick={() => void confirm()}
            className="bg-brand-rust font-semibold text-white hover:bg-brand-rust/80"
          >
            {isSaving ? <><LoaderCircle className="size-4 animate-spin" />Archiving...</> : "Archive project"}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
