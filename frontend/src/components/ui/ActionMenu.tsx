// AI declaration: 50% or more AI-generated
import { LoaderCircle, MoreVertical } from "lucide-react";
import { Fragment, type ReactNode } from "react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/DropdownMenu";

export interface ActionMenuItem {
  id: string;
  label: string;
  icon: ReactNode;
  onSelect: () => void;
  variant?: "default" | "destructive";
  disabled?: boolean;
  pending?: boolean;
  pendingLabel?: string;
  /** Accessible label used when rendered directly as a single icon button. */
  ariaLabel?: string;
  /** Tooltip title used when rendered directly as a single icon button. */
  title?: string;
  separatorBefore?: boolean;
}

export interface ActionMenuProps {
  actions: ActionMenuItem[];
  triggerLabel: string;
  triggerTitle?: string;
  align?: "start" | "center" | "end";
}

export function ActionMenu({
  actions,
  triggerLabel,
  triggerTitle = "Actions",
  align = "end",
}: ActionMenuProps) {
  if (actions.length === 0) return null;

  if (actions.length === 1) {
    const [action] = actions;
    const isDestructive = action.variant === "destructive";
    return (
      <button
        type="button"
        onClick={action.onSelect}
        disabled={action.disabled || action.pending}
        aria-busy={action.pending || undefined}
        aria-label={action.ariaLabel ?? action.label}
        title={action.title ?? action.label}
        className={
          isDestructive
            ? "inline-flex size-7 shrink-0 items-center justify-center rounded-md text-destructive transition hover:bg-destructive/10 focus-visible:outline-2 focus-visible:outline-ring disabled:opacity-60"
            : "inline-flex size-7 shrink-0 items-center justify-center rounded-md text-foreground hover:bg-muted focus-visible:outline-2 focus-visible:outline-ring disabled:opacity-60"
        }
      >
        {action.pending ? (
          <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
        ) : (
          action.icon
        )}
      </button>
    );
  }

  const isAnyPending = actions.some((action) => action.pending);

  return (
    <DropdownMenu>
      <DropdownMenuTrigger
        aria-label={triggerLabel}
        aria-busy={isAnyPending || undefined}
        title={triggerTitle}
        className="inline-flex size-7 shrink-0 items-center justify-center rounded-md text-foreground hover:bg-muted focus-visible:outline-2 focus-visible:outline-ring"
      >
        {isAnyPending ? (
          <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
        ) : (
          <MoreVertical className="size-4" aria-hidden="true" />
        )}
      </DropdownMenuTrigger>
      <DropdownMenuContent align={align} className="w-auto min-w-44">
        {actions.map((action, index) => (
          <Fragment key={action.id}>
            {action.separatorBefore && index > 0 && <DropdownMenuSeparator />}
            <DropdownMenuItem
              variant={action.variant}
              disabled={action.disabled || action.pending}
              onClick={action.onSelect}
            >
              {action.pending ? (
                <LoaderCircle
                  className="size-4 animate-spin"
                  aria-hidden="true"
                />
              ) : (
                action.icon
              )}
              {action.pending ? (action.pendingLabel ?? action.label) : action.label}
            </DropdownMenuItem>
          </Fragment>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
