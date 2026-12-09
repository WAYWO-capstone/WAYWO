# AI Usage

This file records how the WAYWO team used AI tools during the project: which tools, which features they helped build, and how we checked what they produced.

## Where this information comes from

- **The AI Declaration in each pull request.** Since 2026-11-08 ([#274](https://github.com/WAYWO-capstone/WAYWO/pull/274)), the [PR template](.github/pull_request_template.md) asks the author to say whether AI was used, which tool, and how. 46 merged PRs declare AI use and 11 declare none.
- **Commit trailers.** Some commits name an AI tool as co-author (`Co-authored-by: Cursor` or `Co-authored-by: Claude`).
- **Review threads.** Problems listed below as "found and corrected" come from review comments on GitHub and the commits that fixed them.

PRs merged before 2026-11-08 had no required declaration. A few authors wrote one anyway, and those are included. Other AI use from that period is not recorded here.

## Per-file declarations

Every source file the team wrote starts with a comment that gives one of the three course levels:

- `AI declaration: No substantial AI-generated code`
- `AI declaration: Below 50% AI-generated`
- `AI declaration: 50% or more AI-generated`

Tool-generated files have no declaration: Alembic migrations, shadcn/ui primitives and `*.gen.ts`. [admin/ai-declarations-review.md](admin/ai-declarations-review.md) explains how each level was estimated from the PR history, lists the evidence for every file, and records each author's confirmation.

## Tools used

| Tool | Type | Used in (examples) |
|---|---|---|
| **GitHub Copilot** (VS Code, Copilot SDK in VS Code, Zed) | IDE assistant and agent | [#278](https://github.com/WAYWO-capstone/WAYWO/pull/278), [#285](https://github.com/WAYWO-capstone/WAYWO/pull/285), [#289](https://github.com/WAYWO-capstone/WAYWO/pull/289), [#294](https://github.com/WAYWO-capstone/WAYWO/pull/294), [#314](https://github.com/WAYWO-capstone/WAYWO/pull/314), [#315](https://github.com/WAYWO-capstone/WAYWO/pull/315), [#341](https://github.com/WAYWO-capstone/WAYWO/pull/341), [#342](https://github.com/WAYWO-capstone/WAYWO/pull/342), [#364](https://github.com/WAYWO-capstone/WAYWO/pull/364), [#369](https://github.com/WAYWO-capstone/WAYWO/pull/369)–[#371](https://github.com/WAYWO-capstone/WAYWO/pull/371), [#373](https://github.com/WAYWO-capstone/WAYWO/pull/373), [#388](https://github.com/WAYWO-capstone/WAYWO/pull/388), [#393](https://github.com/WAYWO-capstone/WAYWO/pull/393); also used to help review [#432](https://github.com/WAYWO-capstone/WAYWO/pull/432) |
| **Microsoft Copilot** | Chat assistant | [#146](https://github.com/WAYWO-capstone/WAYWO/pull/146) (issue-import script and its README), [#292](https://github.com/WAYWO-capstone/WAYWO/pull/292) (branch-lock workflow) |
| **OpenAI Codex** | Coding agent | [#279](https://github.com/WAYWO-capstone/WAYWO/pull/279) (test for the Publish button on the edit page) |
| **Claude Code** | Coding agent (terminal / IDE) | [#286](https://github.com/WAYWO-capstone/WAYWO/pull/286), [#316](https://github.com/WAYWO-capstone/WAYWO/pull/316), [#320](https://github.com/WAYWO-capstone/WAYWO/pull/320), [#326](https://github.com/WAYWO-capstone/WAYWO/pull/326), [#362](https://github.com/WAYWO-capstone/WAYWO/pull/362), [#372](https://github.com/WAYWO-capstone/WAYWO/pull/372), [#377](https://github.com/WAYWO-capstone/WAYWO/pull/377), [#391](https://github.com/WAYWO-capstone/WAYWO/pull/391), [#428](https://github.com/WAYWO-capstone/WAYWO/pull/428), [#429](https://github.com/WAYWO-capstone/WAYWO/pull/429), [#432](https://github.com/WAYWO-capstone/WAYWO/pull/432); co-author of commit `097dda4` (PR title check) |
| **Claude** (chat) | Chat assistant | [#198](https://github.com/WAYWO-capstone/WAYWO/pull/198), [#240](https://github.com/WAYWO-capstone/WAYWO/pull/240), [#266](https://github.com/WAYWO-capstone/WAYWO/pull/266), [#346](https://github.com/WAYWO-capstone/WAYWO/pull/346), [#349](https://github.com/WAYWO-capstone/WAYWO/pull/349), [#365](https://github.com/WAYWO-capstone/WAYWO/pull/365)–[#367](https://github.com/WAYWO-capstone/WAYWO/pull/367), [#375](https://github.com/WAYWO-capstone/WAYWO/pull/375), [#376](https://github.com/WAYWO-capstone/WAYWO/pull/376), [#385](https://github.com/WAYWO-capstone/WAYWO/pull/385), [#387](https://github.com/WAYWO-capstone/WAYWO/pull/387), [#389](https://github.com/WAYWO-capstone/WAYWO/pull/389), [#390](https://github.com/WAYWO-capstone/WAYWO/pull/390), [#392](https://github.com/WAYWO-capstone/WAYWO/pull/392) |
| **Cursor** | AI code editor | Co-author of commits `65c9498` (password hashing and JWT libraries, [#100](https://github.com/WAYWO-capstone/WAYWO/pull/100)) and `5e994be`, `dbdf44c` (saved Playwright login sessions, [#375](https://github.com/WAYWO-capstone/WAYWO/pull/375)). No PR declaration names Cursor. |
| **ChatGPT** | Chat assistant | [#379](https://github.com/WAYWO-capstone/WAYWO/pull/379) (debugging, matching colours and styles to the mockup) |
| **Google Antigravity** | Coding agent / IDE | [#383](https://github.com/WAYWO-capstone/WAYWO/pull/383), [#392](https://github.com/WAYWO-capstone/WAYWO/pull/392), [#393](https://github.com/WAYWO-capstone/WAYWO/pull/393) |

## How we check AI-written code

The same checks apply to every PR, whoever wrote the code:

1. **Declaration.** The author fills in the AI Declaration in the PR template: one of the three levels for the whole PR, and an "AI-assisted files" list giving each file's level (or "None"). The [PR AI declaration](.github/workflows/pr-ai-declaration.yml) check fails the PR if either part is missing. It also warns when a listed file isn't changed in the PR, or its header doesn't match the level given. Before this check (PRs up to [#432](https://github.com/WAYWO-capstone/WAYWO/pull/432)), the template only asked "AI used: yes/no", with the tool and how it was used.
2. **Peer review.** At least one teammate reviews and approves the PR before merge. Many reviewers also run the feature locally and attach screenshots.
3. **CI.** [ci-tests.yml](.github/workflows/ci-tests.yml) runs the backend tests (pytest) and Pylint, plus the frontend tests (Vitest), build and lint (oxlint). The Playwright E2E job was added in [#372](https://github.com/WAYWO-capstone/WAYWO/pull/372). [naming-conventions.yml](.github/workflows/naming-conventions.yml) enforces naming rules ([#429](https://github.com/WAYWO-capstone/WAYWO/pull/429)).
4. **Author review.** Several declarations say the author directed the work and reviewed or edited the output (e.g. [#286](https://github.com/WAYWO-capstone/WAYWO/pull/286), [#326](https://github.com/WAYWO-capstone/WAYWO/pull/326), [#362](https://github.com/WAYWO-capstone/WAYWO/pull/362), [#365](https://github.com/WAYWO-capstone/WAYWO/pull/365), [#429](https://github.com/WAYWO-capstone/WAYWO/pull/429)).

## Features AI helped build

| # | Feature | PRs (tool) | What AI did | Detailed example |
|---|---|---|---|---|
| 1 | **US 26: Upload Project Files** | [#286](https://github.com/WAYWO-capstone/WAYWO/pull/286), [#316](https://github.com/WAYWO-capstone/WAYWO/pull/316), [#320](https://github.com/WAYWO-capstone/WAYWO/pull/320), [#326](https://github.com/WAYWO-capstone/WAYWO/pull/326) (Claude Code) | Planned the upload design; wrote API plumbing, the upload manager, UI from the Figma design, and tests | [Yes](#1-us-26-upload-project-files) |
| 2 | **US 19: Document Problems and Solutions** (links between updates) | [#289](https://github.com/WAYWO-capstone/WAYWO/pull/289), [#314](https://github.com/WAYWO-capstone/WAYWO/pull/314) (Copilot) | Backend and frontend implementation, tests, API type generation | [Yes](#2-us-19-problem-and-solution-links) |
| 3 | **US 20: Chronological Updates** (history filters and sorting) | [#285](https://github.com/WAYWO-capstone/WAYWO/pull/285) (Copilot) | Added filter and sort to the history query; refactored arguments to pass Pylint | [Yes](#3-us-20-history-filters-and-sorting) |
| 4 | **US 16: Attach Media** to updates | [#342](https://github.com/WAYWO-capstone/WAYWO/pull/342) (Copilot), [#377](https://github.com/WAYWO-capstone/WAYWO/pull/377) (Claude Code), [#383](https://github.com/WAYWO-capstone/WAYWO/pull/383) (Antigravity), [#388](https://github.com/WAYWO-capstone/WAYWO/pull/388) (Copilot) | Media upload API, background image processing, attachment UI, signed display URLs, tests | [Yes](#4-us-16-attach-media-to-updates) |
| 5 | **US 43: Edit or Delete Uploaded Media** | [#364](https://github.com/WAYWO-capstone/WAYWO/pull/364) (Copilot), [#392](https://github.com/WAYWO-capstone/WAYWO/pull/392) (Antigravity / Claude) | Delete API with storage cleanup, delete/replace UI, tests | [Yes](#5-us-43-edit-or-delete-uploaded-media) |
| 6 | **US 21: Preview Project** (project banner, preview UI) | [#378](https://github.com/WAYWO-capstone/WAYWO/pull/378) (Copilot, closed), [#393](https://github.com/WAYWO-capstone/WAYWO/pull/393) (Copilot, Antigravity), [#379](https://github.com/WAYWO-capstone/WAYWO/pull/379) (ChatGPT) | Banner persistence and tests, client-side cropping; debugging and styling of the preview card | [Yes](#6-us-21-project-banners) |
| 7 | **US 29: Describe Resources** | [#428](https://github.com/WAYWO-capstone/WAYWO/pull/428) (Claude Code) | Wrote the endpoint tests | [Yes](#7-us-29-describe-resources) |
| 8 | **Archived projects** ([#258](https://github.com/WAYWO-capstone/WAYWO/issues/258)) | [#362](https://github.com/WAYWO-capstone/WAYWO/pull/362) (Claude Code), [#373](https://github.com/WAYWO-capstone/WAYWO/pull/373) (Copilot) | Implementation plan for the backend; frontend implementation and tests | [Yes](#8-archived-projects) |
| 9 | **US 6: Follow a creator** | [#198](https://github.com/WAYWO-capstone/WAYWO/pull/198) (Claude), [#315](https://github.com/WAYWO-capstone/WAYWO/pull/315) (Copilot) | Unit tests and code clean-up for the follow button; list of followed creators | No |
| 10 | **Project drafts, cancel and publish** | [#278](https://github.com/WAYWO-capstone/WAYWO/pull/278) (Copilot), [#279](https://github.com/WAYWO-capstone/WAYWO/pull/279) (Codex), [#370](https://github.com/WAYWO-capstone/WAYWO/pull/370), [#371](https://github.com/WAYWO-capstone/WAYWO/pull/371) (Copilot) | Cancel/discard flow, frontend tests, debugging | No |
| 11 | **Profile and update UX improvements** (click-to-edit, profile buttons, avatar menu, external links) | [#391](https://github.com/WAYWO-capstone/WAYWO/pull/391) (Claude Code), [#294](https://github.com/WAYWO-capstone/WAYWO/pull/294), [#341](https://github.com/WAYWO-capstone/WAYWO/pull/341), [#369](https://github.com/WAYWO-capstone/WAYWO/pull/369) (Copilot) | UI logic and tests | No |
| 12 | **End-to-end testing** (Playwright) | [#266](https://github.com/WAYWO-capstone/WAYWO/pull/266), [#349](https://github.com/WAYWO-capstone/WAYWO/pull/349), [#365](https://github.com/WAYWO-capstone/WAYWO/pull/365)–[#367](https://github.com/WAYWO-capstone/WAYWO/pull/367), [#372](https://github.com/WAYWO-capstone/WAYWO/pull/372), [#375](https://github.com/WAYWO-capstone/WAYWO/pull/375), [#376](https://github.com/WAYWO-capstone/WAYWO/pull/376), [#385](https://github.com/WAYWO-capstone/WAYWO/pull/385), [#387](https://github.com/WAYWO-capstone/WAYWO/pull/387), [#389](https://github.com/WAYWO-capstone/WAYWO/pull/389), [#390](https://github.com/WAYWO-capstone/WAYWO/pull/390) (Claude, Claude Code, Cursor) | Playwright setup and README, DB reset and seed script, fixtures, saved login sessions, test cases, CI job | No |
| 13 | **Team tooling** (naming-convention checks, task importer, board sync, branch lock) | [#429](https://github.com/WAYWO-capstone/WAYWO/pull/429), [#432](https://github.com/WAYWO-capstone/WAYWO/pull/432) (Claude Code), [#346](https://github.com/WAYWO-capstone/WAYWO/pull/346) (Claude), [#146](https://github.com/WAYWO-capstone/WAYWO/pull/146), [#292](https://github.com/WAYWO-capstone/WAYWO/pull/292) (Microsoft Copilot) | Repository audit and scripted renames, lint rules, script debugging, READMEs | [Yes](#9-naming-convention-enforcement) |

Nine of the 13 features have a detailed example below.

## Detailed examples

A note on "problems found and corrected": the PR declarations say which part of the work AI helped with, but not who wrote each line. Each item below says whether the problem was in a part the author declared as AI-assisted.

### 1. US 26: Upload Project Files

**Upload manager, [#316](https://github.com/WAYWO-capstone/WAYWO/pull/316) (Claude Code).** The author used Claude Code to compare designs for direct-to-storage (R2) uploads, then split the work into tasks and wrote the code with it.

- Files: [use-upload-manager.ts](frontend/src/lib/uploads/use-upload-manager.ts), [r2-upload.ts](frontend/src/lib/uploads/r2-upload.ts), [validate.ts](frontend/src/lib/uploads/validate.ts), [progress.ts](frontend/src/lib/uploads/progress.ts)
- Tests: [upload-manager.test.tsx](frontend/tests/upload-manager.test.tsx), [r2-upload.test.ts](frontend/tests/r2-upload.test.ts), [upload-validate.test.ts](frontend/tests/upload-validate.test.ts), [upload-progress.test.ts](frontend/tests/upload-progress.test.ts)
- Review: the reviewer requested changes. The upload `run` function had one very large `try` block, and the effects that block navigation during an upload had no explanation.
- Corrected: `run` was split into smaller steps (`e3263bc`) and comments were added.

**Upload API and persistence, [#286](https://github.com/WAYWO-capstone/WAYWO/pull/286) (Claude Code).** Claude Code wrote plumbing that followed the team's plan, wrote the tests, and helped fix the generated Alembic migration. The author directed the work and edited the output.

- Files: [backend/app/media/service.py](backend/app/media/service.py), [kinds.py](backend/app/media/kinds.py), [backend/app/projects/resources/](backend/app/projects/resources/)
- Tests: [test_uploads.py](backend/tests/media/test_uploads.py), [test_kinds.py](backend/tests/media/test_kinds.py), [resources/test_router.py](backend/tests/projects/resources/test_router.py)
- Problem found in review (AI-assisted plumbing): the presigned upload URL stays valid for 15 minutes. A different file could therefore be uploaded to the same location after the backend had already marked it `READY`.
- Corrected: the presigned URL now signs `If-None-Match: *`, so the upload only succeeds if no object exists yet (`ec5607c`).

**Resource upload UI, [#320](https://github.com/WAYWO-capstone/WAYWO/pull/320) (Claude Code).** Claude Code reproduced the Figma design.

- Files: [UploadDropzone.tsx](frontend/src/components/uploads/UploadDropzone.tsx), [UploadRow.tsx](frontend/src/components/uploads/UploadRow.tsx), [ProjectResources.tsx](frontend/src/components/projects/resources/ProjectResources.tsx)
- Tests: [upload-dropzone.test.tsx](frontend/tests/upload-dropzone.test.tsx), [project-resources.test.tsx](frontend/tests/project-resources.test.tsx)
- Problem found in review (AI-generated UI): moving from one owned project to another kept the same component mounted, so files from the first project could appear on the second.
- Corrected: the component is now keyed by project (`<OwnerResources key={projectId} />`, `5f6ffa8`).

**Integration, [#326](https://github.com/WAYWO-capstone/WAYWO/pull/326) (Claude Code).**

- Problems found in review (AI-written plumbing): a type was exported but never imported, and file-size formatting was duplicated.
- Corrected in `e372de1`: the formatting moved into [format.ts](frontend/src/lib/uploads/format.ts). The [uploads-api.test.ts](frontend/tests/uploads-api.test.ts) tests were added in the same PR.

### 2. US 19: Problem and solution links

**Backend, [#289](https://github.com/WAYWO-capstone/WAYWO/pull/289) (Copilot SDK in VS Code).** This PR replaced the first problem/solution endpoint ([#270](https://github.com/WAYWO-capstone/WAYWO/pull/270), no AI declared) with references between updates. Each reference has a reason, such as `SOLVES` or `RELATED_TO`. Copilot helped with the implementation, the tests and the API types.

- Files: [service.py](backend/app/projects/updates/service.py), [repository.py](backend/app/projects/updates/repository.py), [schemas.py](backend/app/projects/updates/schemas.py), migration `745e6a10cb82`
- Tests: [test_router_references.py](backend/tests/projects/updates/test_router_references.py) (707 lines)

Problems found in review (all in the AI-assisted implementation) and how they were corrected:

| Problem | Correction |
|---|---|
| A could `SOLVES` B while B also `SOLVES` A, and `SOLVES` could come from any type of update | Added `_validate_reference_types` and `get_reverse_reference_source_ids` (`7fe04ff`) |
| No test covered changing only the reason of an existing reference (a SQLAlchemy row switch) | Test added |
| The field name `update_id` was ambiguous | Renamed |
| The API required `reason`, but the database defaulted it to `RELATED_TO` | The API now defaults to `RELATED_TO` |

**Frontend, [#314](https://github.com/WAYWO-capstone/WAYWO/pull/314) (Copilot SDK in VS Code).**

- Files: [UpdateReferenceEditor.tsx](frontend/src/components/projects/UpdateReferenceEditor.tsx), [UpdateItem.tsx](frontend/src/components/projects/UpdateItem.tsx), [UpdateHistory.tsx](frontend/src/components/projects/UpdateHistory.tsx)
- Tests: [update-create.test.tsx](frontend/tests/update-create.test.tsx), [update-timeline.test.tsx](frontend/tests/update-timeline.test.tsx), and the E2E test [update-reference-navigation.spec.ts](frontend/e2e/projects/update-reference-navigation.spec.ts)
- Review: the reviewer noted that `getAllProjectUpdates` is expensive. The PR was approved, with a dedicated endpoint left as a later optimization.

### 3. US 20: History filters and sorting

**[#285](https://github.com/WAYWO-capstone/WAYWO/pull/285) (GitHub Copilot).** The author built the filter and sort dropdowns. They then prompted Copilot to change `list_project_updates` to accept those filters and sort orders. Copilot also combined `limit`, `offset`, `filter` and `sort` into one `UpdateListOptions` object. This kept the function within Pylint's five-argument limit.

- Files: [repository.py](backend/app/projects/updates/repository.py), [schemas.py](backend/app/projects/updates/schemas.py) (`UpdateListOptions`), [UpdateHistory.tsx](frontend/src/components/projects/UpdateHistory.tsx), [DropdownMenu.tsx](frontend/src/components/ui/DropdownMenu.tsx)
- Tests: [test_service.py](backend/tests/projects/updates/test_service.py)
- Checked: the author reviewed Copilot's patch and regenerated the frontend API types. A reviewer requested changes.
- Problem found in review (in the frontend part the author wrote, not the AI part): when the filters matched nothing, the page said "No updates yet."
- Corrected: the empty state now suggests changing the filters, and a dot on the filter button shows when a filter is active (`4b55a80`).

### 4. US 16: Attach media to updates

**Media API, [#342](https://github.com/WAYWO-capstone/WAYWO/pull/342) (GitHub Copilot).** Copilot looked at the existing upload code, then helped implement media on updates and wrote tests.

- Files: [backend/app/projects/updates/media/](backend/app/projects/updates/media/), migration `a2b71c8e9d14`
- Tests: [test_media.py](backend/tests/projects/updates/test_media.py)

Problems found in review (AI-assisted implementation), corrected in `78d2cdd`:

| Problem | Correction |
|---|---|
| `media_service` was optional. If it was left out, attachments were silently dropped while the request still returned 201 | Made required |
| The same upload ID sent twice returned a 409 saying "try uploading it again", which would not help | Duplicate IDs are now removed during validation, with a test |
| Update-media serialization was copied in two places | One helper, `UpdateMediaRead.from_model` |
| An unnecessary `getattr(update, "media", [])` | Replaced with `update.media` |
| Files of deleted updates stayed in storage forever | Out of scope for this story; storage cleanup was built later in [#364](https://github.com/WAYWO-capstone/WAYWO/pull/364) |

**Attachment UI, [#383](https://github.com/WAYWO-capstone/WAYWO/pull/383) (Google Antigravity).** Antigravity helped build the components, check edge cases and write unit tests.

- Files: [UpdateMediaAttachments.tsx](frontend/src/components/projects/UpdateMediaAttachments.tsx), [UploadTile.tsx](frontend/src/components/uploads/UploadTile.tsx)
- Tests: [update-media-attachments.test.tsx](frontend/tests/update-media-attachments.test.tsx)
- Problem found in review: in the edit form, a new upload did not count as a change, so Save stayed disabled.
- Corrected: media is now attached when the user saves (`a610ce3`). The reviewer's other two points were moved to US 43 and [#248](https://github.com/WAYWO-capstone/WAYWO/issues/248).

**Background image processing, [#377](https://github.com/WAYWO-capstone/WAYWO/pull/377) (Claude Code).**

- Files: [processing.py](backend/app/media/processing.py), [images.py](backend/app/media/images.py)
- Tests: [test_processing.py](backend/tests/media/test_processing.py), [test_images.py](backend/tests/media/test_images.py)
- Problem found in review: an image variant was named "timeline", a frontend term.
- Corrected: renamed (`79c70c7`).

### 5. US 43: Edit or delete uploaded media

**Delete API, [#364](https://github.com/WAYWO-capstone/WAYWO/pull/364) (GitHub Copilot SDK).** Copilot assisted with the implementation, the tests and validation.

- Files: [media/service.py](backend/app/media/service.py), [updates/media/router.py](backend/app/projects/updates/media/router.py)
- Tests: [test_media.py](backend/tests/projects/updates/test_media.py), [test_uploads.py](backend/tests/media/test_uploads.py)
- Problem found in review (AI-assisted implementation): files were deleted from R2 storage inside the request. If that failed halfway, an update could be left with broken attachments.
- Corrected (`644980c`): the database rows are now deleted first. Storage cleanup is queued to run after the commit and retries temporary errors up to three times. The author also noted the remaining limit: the queue is not persistent, so a server restart can lose pending cleanup.

**Delete/replace UI, [#392](https://github.com/WAYWO-capstone/WAYWO/pull/392) (Antigravity / Claude).**

- Files: [DeleteConfirmationDialog.tsx](frontend/src/components/ui/DeleteConfirmationDialog.tsx), [EditUpdateForm.tsx](frontend/src/components/projects/EditUpdateForm.tsx)
- Tests: [delete-confirmation-dialog.test.tsx](frontend/tests/delete-confirmation-dialog.test.tsx), plus backend tests for deletion, replacement and rollback in [test_media.py](backend/tests/projects/updates/test_media.py)
- Checked: the reviewer tested the full upload, delete and add flow by hand before approving.

### 6. US 21: Project banners

**First attempt, [#378](https://github.com/WAYWO-capstone/WAYWO/pull/378) (GitHub Copilot, closed).** The author wrote that Copilot "did the heavy lifting" on the backend and wrote the async functions in `project-banner.tsx`. The PR was closed and replaced by [#393](https://github.com/WAYWO-capstone/WAYWO/pull/393) (Copilot and Antigravity), which has a cleaner history.

**Final version, [#393](https://github.com/WAYWO-capstone/WAYWO/pull/393).**

- Design change: #393 dropped server-side cropping. Images are cropped in the browser, and the backend only attaches the processed image (`74b62f7`, `036e473`, `fe7ab63`).
- Files: [banner_service.py](backend/app/projects/project/banner_service.py), [BannerEditor.tsx](frontend/src/components/projects/BannerEditor.tsx), [ProjectBanner.tsx](frontend/src/components/projects/ProjectBanner.tsx)
- Tests: [test_banner_service.py](backend/tests/projects/project/test_banner_service.py) (266 lines)
- Checked: the reviewer of the backend confirmed the tests were relevant and passing. A second reviewer tested upload, crop, replace and remove by hand.
- Problem found in review (code first written with Copilot in #378): the author of #378 reviewed their own file and found `project-banner.tsx` too large.
- Corrected: the editor was split into `BannerEditor.tsx`, and the "Add banner" button was moved above the title so users can find it (`c79c9b4`).

### 7. US 29: Describe resources

**[#428](https://github.com/WAYWO-capstone/WAYWO/pull/428) (Claude Code).** Claude Code wrote the endpoint tests in [test_router.py](backend/tests/projects/resources/test_router.py). The endpoint itself is in [schemas.py](backend/app/projects/resources/schemas.py) and [service.py](backend/app/projects/resources/service.py). This PR was merged into the `iteration-6` branch.

- Problem found in review: the description check rejected only ASCII control characters. Unicode C1 controls such as `U+0085` were accepted, and the AI-written tests did not cover that case.
- Corrected (`aa00cd2`): the check now rejects every character in Unicode category `Cc` except tab, CR and LF. It runs before `strip()`, so controls at either end are rejected rather than silently trimmed. Tests were added for C1 characters, DEL, controls at both ends, and the edit (PATCH) path.

### 8. Archived projects

**Backend, [#362](https://github.com/WAYWO-capstone/WAYWO/pull/362) (Claude Code).** Claude Code analysed the existing status flow and proposed a step-by-step plan for the backend changes, the migration and the tests. The author made the changes, ran the test suite locally, and had Claude Code review the code before opening the PR.

- Files: [service.py](backend/app/projects/project/service.py), migration `d4e7a1c93b52`
- Tests: [test_service.py](backend/tests/projects/project/test_service.py), [test_router.py](backend/tests/projects/project/test_router.py)
- Review: the reviewer requested changes because the frontend CI failed. The PR removed the `unpublish` endpoint, and frontend code still used it.
- Corrected: the frontend was updated so CI passed before merge (`b30af31`).

**Frontend, [#373](https://github.com/WAYWO-capstone/WAYWO/pull/373) (GitHub Copilot).**

- Files: [ProjectStatusControl.tsx](frontend/src/components/projects/ProjectStatusControl.tsx), [ProjectArchiveDialog.tsx](frontend/src/components/projects/ProjectArchiveDialog.tsx)
- Tests: [project-status-control.test.tsx](frontend/tests/project-status-control.test.tsx)
- Problems found in review: one accidental click could archive a project, and the status menu stayed open after losing focus.
- Corrected: a confirmation dialog was added (`6e3c8de`), and the menu now closes on blur (`fd02e2c`).

### 9. Naming-convention enforcement

**[#429](https://github.com/WAYWO-capstone/WAYWO/pull/429) (Claude Code).** Claude Code checked the repository against the team's naming conventions and renamed 52 component files and 44 constants with scripts. It also wrote the checks that enforce the conventions: [naming-plugin.js](frontend/lint/naming-plugin.js), [test_naming_conventions.py](backend/tests/test_naming_conventions.py) and [naming-conventions.yml](.github/workflows/naming-conventions.yml).

- Checked by the author: `tsc -b`, Vitest (233/234; the one failure also fails on `main`) and oxlint.
- Checked by a reviewer: TypeScript and the Vitest suite run locally, 234/234 passing.

Problems found in review (both in AI-written checks):

| Problem | Correction |
|---|---|
| `is_plural` treated every word ending in "s" as plural, so a singular table name like `status` passed | Added a list of singular words that end in "s" and a rule for words ending in "-ss", plus tests for both outcomes (`48c1706`) |
| The lint rule allowed PascalCase for any function, not only React components | A PascalCase function must now return JSX (`a69b565`) |

The known gaps that remain are documented in the review thread: components that return only `children` or `null`, and components wrapped in `memo()` or `forwardRef()`.

The other tooling PR, the task importer ([#432](https://github.com/WAYWO-capstone/WAYWO/pull/432), Claude Code), was checked the same way. A reviewer used Copilot to run `py_compile`, a parser smoke test and `--dry-run`. A second reviewer ran `--dry-run` against the real user stories.

## Recurring patterns

- **Tests were the most common use of AI.** Most declarations mention generating tests. Reviews still found missing cases, such as the C1 control characters in #428, the row-switch case in #289 and plural edge cases in #429. Reviewers ask for those cases explicitly.
- **AI-written code tended to be correct on the main path but weak at boundaries.** Examples: state leaking between projects (#320), attachments silently dropped (#342), files overwritten after verification (#286), and partial storage cleanup (#364). Each was caught in review and fixed before merge.
- **AI output sometimes needed restructuring for readability**: large functions split in #316, a bloated component in #378/#393, and duplicated logic in #326 and #342.
