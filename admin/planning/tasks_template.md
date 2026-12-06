<!--
TASKS-ONLY TEMPLATE

Copy this file (for example to iteration_9_tasks.md), replace the example tasks
with your own, then run:

  python admin/planning/create_tasks.py admin/planning/iteration_9_tasks.md --repo WAYWO-capstone/WAYWO --tasks-only --dry-run

Check the output, then run the same command without --dry-run.
This creates Task issues only. It never creates User Stories or Epics.

Rules:
- "# Milestone" is optional. If present, its value must be an existing GitHub milestone.
- Every task goes under the "# Tasks" heading. Do not add other headings
  between tasks: the task list ends at the next heading.
- Each task starts with "- [ ] " and a title. A "Task N: " prefix is removed.
- All lines under a task are optional and must be indented by two spaces:
    US            Number of an EXISTING User Story on GitHub (issue titled "US 34: ...").
                  The task is linked to it as a sub-issue. Leave it out for a
                  task that does not belong to a story.
    Ideal time    2, 4, 6, 10 or 16 hours also adds the 1SP, 2SP, 3SP, 5SP or 8SP label.
    Labels        Comma-separated GitHub labels; they must already exist.
    Details       Becomes the task's description.
    Dependencies  Free text, shown in the task.
- Keep task titles unique and do not rename them after importing. The script
  finds tasks it already created by their title, so a renamed task is created again.
-->

# Milestone
iteration 9

# Tasks

- [ ] Task 1: Implement saved projects API
  - US: 34
  - Ideal time: 4 hours
  - Labels: `backend`, `discovery`
  - Details: Add save, unsave, and list endpoints with a uniqueness rule per user.
  - Dependencies: Existing project model
- [ ] Task 2: Build save UI
  - US: 34
  - Ideal time: 4 hours
  - Labels: `frontend`, `discovery`
  - Details: Add a save/unsave action on projects and a saved projects page.
  - Dependencies: Task 1
- [ ] Task 3: Update the deployment guide
  - Ideal time: 2 hours
  - Labels: `documentation`
  - Details: This task has no "US:" line, so it is created on its own, not under a story.
  - Dependencies: None
