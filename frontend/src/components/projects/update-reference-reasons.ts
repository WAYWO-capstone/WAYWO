// AI declaration: Below 50% AI-generated
import type {
  UpdateReferenceRead,
  UpdateReferenceReason,
} from "@/api/models";

export const UPDATE_REFERENCE_REASON_LABELS: Record<
  UpdateReferenceRead["reason"],
  string
> = {
  SOLVES: "Solves",
  PARTIALLY_SOLVES: "Partially solves",
  RELATED_TO: "Related to",
  SOLVED_BY: "Solved by",
  PARTIALLY_SOLVED_BY: "Partially solved by",
};

const EDITABLE_REASONS: Record<UpdateReferenceReason, true> = {
  RELATED_TO: true,
  SOLVES: true,
  PARTIALLY_SOLVES: true,
};

export const updateReferenceReasonOptions = (
  Object.keys(EDITABLE_REASONS) as UpdateReferenceReason[]
).map((value) => ({
  value,
  label: UPDATE_REFERENCE_REASON_LABELS[value],
}));
