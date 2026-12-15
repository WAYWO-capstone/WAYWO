// AI declaration: No substantial AI-generated code

import type { ProjectView } from "@/api/models";
import {
  statusBackgroundSelected,
  statusClasses,
  statusLabel,
} from "@/lib/project-status";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTrigger,
} from "../ui/Dialog";
import { Button } from "../ui/Button";
import { Edit, LoaderCircle } from "lucide-react";
import { ToggleGroup, ToggleGroupItem } from "../ui/ToggleGroup";
import { useState } from "react";
import { cn } from "cn";
import { ProjectArchiveDialog } from "./ProjectArchiveDialog";

interface ProjectStatusControlProps {
  status: ProjectView["status"];
  isOwner: boolean;
  isSaving: boolean;
  error: string | null;
  onChange: (status: ProjectView["status"]) => Promise<void>;
}

interface StatusChangerOption {
  status: ProjectView["status"];
  description: string;
  label: string;
}

const renderOption = (option: StatusChangerOption) => {
  const selectedBackgroundColor = statusBackgroundSelected(option.status);
  const overrideStyles = `data-pressed:${selectedBackgroundColor} data-pressed:border-accent
    aria-pressed:${selectedBackgroundColor}
    hover:${selectedBackgroundColor}`;
  return (
    <ToggleGroupItem
      key={option.status}
      variant="outline"
      className={cn(
        "flex py-4 min-h-18 min-w-100",
        statusClasses(option.status),
        overrideStyles,
      )}
      value={option.status}
    >
      <div className="flex flex-col items-start gap-1 w-full">
        <div className="font-semibold">{option.label}</div>
        <div className="text-sm text-muted-foreground text-wrap text-left">
          {option.description}
        </div>
      </div>
    </ToggleGroupItem>
  );
};

const getAvailableOptions = (
  currentStatus: ProjectView["status"],
): StatusChangerOption[] => {
  let options: StatusChangerOption[] = [
    {
      status: "DRAFT",
      description: "The project is a draft, and is not visible to the public.",
      label: "Draft",
    },
    {
      status: "ACTIVE",
      description:
        "The project is actively worked on, and is visible to the public.",
      label: "Active",
    },
    {
      status: "COMPLETED",
      description: "The project is completed, and is visible to the public.",
      label: "Completed",
    },
    {
      status: "ARCHIVED",
      description: "The project is hidden from the public.",
      label: "Archived",
    },
  ];

  if (currentStatus === "DRAFT") {
    options = options.filter((option) => option.status !== "ARCHIVED");
  } else {
    options = options.filter((option) => option.status !== "DRAFT");
  }

  return options;
};

export default function ProjectStatusControl(props: ProjectStatusControlProps) {
  const currentStatus = props.status;
  const pillClass = `rounded-full px-5 py-1.5 text-sm font-medium ${statusClasses(currentStatus)} hover:${statusBackgroundSelected(currentStatus)}`;

  const [isDialogOpen, setIsDialogOpen] = useState<boolean>(false);
  const [isArchiveDialogOpen, setIsArchiveDialogOpen] =
    useState<boolean>(false);
  const [selectedStatus, setSelectedStatus] =
    useState<ProjectView["status"]>(currentStatus);
  if (!props.isOwner) {
    return <span className={pillClass}>{statusLabel(currentStatus)}</span>;
  }

  const getHeaderText = () => {
    if (currentStatus === "ARCHIVED") {
      return "Restore Project";
    }
    return "Update Project Status";
  };

  const getConfirmButtonText = () => {
    if (currentStatus === "ARCHIVED") {
      return "Restore";
    }
    return "Update";
  };

  const handleDialogOpenChange = (open: boolean) => {
    setIsDialogOpen(open);
    if (!open) {
      // reset the toggle group's selected status to the current status when the dialog is closed
      setSelectedStatus(currentStatus);
    }
  };

  return (
    <>
      <Dialog open={isDialogOpen} onOpenChange={handleDialogOpenChange}>
        <DialogTrigger
          render={
            <Button variant="outline" className={pillClass}>
              {statusLabel(currentStatus)}
              <Edit />
            </Button>
          }
        />
        <DialogContent className={"min-w-md"}>
          <DialogHeader>{getHeaderText()}</DialogHeader>
          <div className="border-border border rounded-lg p-2 font-semibold min-h-12 items-center flex">
            Current status: {statusLabel(currentStatus)}
          </div>
          <div>
            {currentStatus !== "ARCHIVED" && (
              <ToggleGroup
                defaultValue={[currentStatus]}
                onValueChange={(value) => {
                  if (value.length > 0) {
                    setSelectedStatus(value[0] as ProjectView["status"]);
                  }
                }}
                value={[selectedStatus]}
                orientation="vertical"
              >
                {getAvailableOptions(currentStatus).map(renderOption)}
              </ToggleGroup>
            )}
            {currentStatus === "ARCHIVED" && (
              <div className="text-sm text-muted-foreground">
                Do you wish to restore this project? It will be visible to the
                public again, and you can then update its status.
              </div>
            )}
          </div>

          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => handleDialogOpenChange(false)}
            >
              Cancel
            </Button>
            <Button
              className={"min-w-18"}
              onClick={() => {
                let nextStatus = selectedStatus as ProjectView["status"];
                if (currentStatus === "ARCHIVED") {
                  nextStatus = "ACTIVE"; // doesn't actually set to active, just needs to be non-archived.
                  // the mutation called calls the /restore endpoint, which sets it back to the status it had
                  // before archival.
                }

                if (nextStatus === "ARCHIVED") {
                  setIsArchiveDialogOpen(true);
                  return;
                }

                console.log("setting next status to", nextStatus);
                props
                  .onChange(nextStatus)
                  .then(() => setIsDialogOpen(false))
                  .catch(() => undefined);
              }}
              disabled={
                currentStatus !== "ARCHIVED" && selectedStatus === currentStatus
              }
            >
              {props.isSaving ? (
                <LoaderCircle aria-hidden="true" className="animate-spin" />
              ) : (
                getConfirmButtonText()
              )}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
      {props.error && (
        <p role="alert" className="text-sm text-destructive">
          {props.error}
        </p>
      )}
      <ProjectArchiveDialog
        open={isArchiveDialogOpen}
        isSaving={props.isSaving}
        error={props.error}
        onOpenChange={setIsArchiveDialogOpen}
        onConfirm={() =>
          props.onChange("ARCHIVED").then(() => {
            setIsArchiveDialogOpen(false);
            setIsDialogOpen(false);
          })
        }
      />
    </>
  );
}
