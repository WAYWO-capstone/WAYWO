# AI declaration review

Every source file the team wrote now starts with a draft AI declaration that uses one of the three course levels. **These levels are drafts.** Each teammate should check the files listed under their name, then tick the box or correct the level, both here and in the file's header.

## How the draft levels were chosen

The PR declarations describe AI use for a whole PR, not for each file, so the levels below are estimates.

1. `git blame` links every non-blank line of a file to the PR that introduced it.
2. Each PR's [AI Declaration](../AI_USAGE.md) gives that line a weight. Tests and application code are weighted separately, because many declarations say AI wrote only the tests.
   - **1.0** if the declaration says AI wrote it (e.g. "wrote the tests", "replicated the UI from the Figma design").
   - **0.4** if AI assisted (e.g. "assisted with implementation", "helped write").
   - **0** if AI only planned, reviewed, debugged or corrected grammar; if the PR declares no AI; or if the PR predates the template and has no declaration.
3. The file's estimate is the average weight of its lines.
   - **50% or more AI-generated:** estimate of 0.5 or higher.
   - **Below 50% AI-generated:** 0.05 up to 0.5.
   - **No substantial AI-generated code:** below 0.05.

Special cases:
- The identifier renames in #429 (`8aef253`) are ignored, so those lines count for the author who first wrote them.
- Commits with a Cursor or Claude co-author line count as "assisted".

**Not covered by a declaration:** tool-generated files. These are Alembic migrations and `env.py`, the shadcn/ui primitives (`Button`, `Combobox`, `Dialog`, `DropdownMenu`, `Input`, `InputGroup`, `Textarea`, `lib/utils.ts`), `*.gen.ts`, `__init__.py` package markers and build output.

**Please check:**
- Files whose *Pre-template* column is high: these lines come from PRs merged before declarations were required, so they count as no AI by default.
- Any file where you know AI wrote more or less than its declaration says.

Totals: 295 files. 44 at 50% or more, 108 below 50%, 143 with no substantial AI code.

## amal-sabs (48 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [x] | [.github/workflows/naming-conventions.yml](../.github/workflows/naming-conventions.yml) | 50% or more | 1.00 |  | #429 Claude Code: wrote naming checks (64 lines) |
| [x] | [backend/tests/test_naming_conventions.py](../backend/tests/test_naming_conventions.py) | 50% or more | 1.00 |  | #429 Claude Code: wrote naming checks (95 lines) |
| [x] | [frontend/lint/naming-plugin.js](../frontend/lint/naming-plugin.js) | 50% or more | 1.00 |  | #429 Claude Code: wrote naming checks (128 lines) |
| [x] | [.github/scripts/board.js](../.github/scripts/board.js) | Below 50% | 0.40 |  | #346 Claude: helped write board script (365 lines) |
| [x] | [.github/workflows/board-pr.yml](../.github/workflows/board-pr.yml) | Below 50% | 0.40 |  | #346 Claude: helped write board script (34 lines) |
| [x] | [.github/workflows/board-sync.yml](../.github/workflows/board-sync.yml) | Below 50% | 0.40 |  | #346 Claude: helped write board script (45 lines) |
| [x] | [.github/workflows/pr-links-issue.yml](../.github/workflows/pr-links-issue.yml) | Below 50% | 0.40 |  | #346 Claude: helped write board script (21 lines) |
| [x] | [.github/workflows/iteration-lock.yml](../.github/workflows/iteration-lock.yml) | Below 50% | 0.37 |  | #292 Microsoft Copilot: comments and run command (56 lines) |
| [x] | [backend/app/social/router.py](../backend/app/social/router.py) | Below 50% | 0.19 | 53% | #315 Copilot: assisted implementation, debugging, tests (71 lines) |
| [x] | [frontend/src/components/profile/AccountProfilePage.tsx](../frontend/src/components/profile/AccountProfilePage.tsx) | Below 50% | 0.18 | 55% | #315 Copilot: assisted implementation, debugging, tests (68 lines); #294 Copilot: helped design placeholder sections (22 lines) |
| [x] | [backend/app/social/service.py](../backend/app/social/service.py) | Below 50% | 0.16 | 59% | #315 Copilot: assisted implementation, debugging, tests (24 lines) |
| [x] | [backend/app/social/schemas.py](../backend/app/social/schemas.py) | Below 50% | 0.12 | 70% | #315 Copilot: assisted implementation, debugging, tests (6 lines) |
| [x] | [frontend/src/components/profile/PublicProfilePage.tsx](../frontend/src/components/profile/PublicProfilePage.tsx) | Below 50% | 0.11 | 69% | #315 Copilot: assisted implementation, debugging, tests (26 lines) |
| [x] | [frontend/src/routes/profile.$username.tsx](../frontend/src/routes/profile.$username.tsx) | Below 50% | 0.09 | 77% | #315 Copilot: assisted implementation, debugging, tests (17 lines) |
| [x] | [admin/planning/create_tasks.py](../admin/planning/create_tasks.py) | Below 50% | 0.08 | 80% | #432 Claude Code: helped debug/generalise script (219 lines) |
| [x] | [backend/app/core/config.py](../backend/app/core/config.py) | Below 50% | 0.08 | 81% | #286 Claude Code: some plumbing; wrote tests (3 lines) |
| [x] | [backend/app/core/database.py](../backend/app/core/database.py) | Below 50% | 0.08 | 92% | #429 Claude Code: wrote naming checks (2 lines) |
| [x] | [frontend/src/routes/profile.index.tsx](../frontend/src/routes/profile.index.tsx) | Below 50% | 0.07 | 83% | #294 Copilot: helped design placeholder sections (9 lines); #315 Copilot: assisted implementation, debugging, tests (1 lines) |
| [x] | [backend/tests/accounts/users/test_profile.py](../backend/tests/accounts/users/test_profile.py) | 50% or more | 0.04 | 90% | #315 Copilot: assisted implementation, debugging, tests (29 lines); corrected by amal-sabs: AI wrote most of these tests |
| [x] | [backend/tests/social/test_follows.py](../backend/tests/social/test_follows.py) | 50% or more | 0.04 | 89% | #315 Copilot: assisted implementation, debugging, tests (17 lines); corrected by amal-sabs: AI wrote most of these tests |
| [x] | [backend/app/accounts/users/schemas.py](../backend/app/accounts/users/schemas.py) | No substantial | 0.03 | 91% | #315 Copilot: assisted implementation, debugging, tests (4 lines) |
| [x] | [.github/workflows/ci-tests.yml](../.github/workflows/ci-tests.yml) | No substantial | 0.01 | 61% | #286 Claude Code: some plumbing; wrote tests (2 lines); #429 Claude Code: wrote naming checks (1 lines) |
| [x] | [.github/workflows/check-pr-title.yml](../.github/workflows/check-pr-title.yml) | No substantial | 0.00 | 86% | - |
| [x] | [.github/workflows/create-acceptance-test-existing.yml](../.github/workflows/create-acceptance-test-existing.yml) | No substantial | 0.00 | 100% | - |
| [x] | [.github/workflows/create-acceptance-test.yml](../.github/workflows/create-acceptance-test.yml) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/auth/exceptions.py](../backend/app/accounts/auth/exceptions.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/auth/models.py](../backend/app/accounts/auth/models.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/auth/repository.py](../backend/app/accounts/auth/repository.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/auth/security.py](../backend/app/accounts/auth/security.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/users/dependencies.py](../backend/app/accounts/users/dependencies.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/users/exceptions.py](../backend/app/accounts/users/exceptions.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/users/models.py](../backend/app/accounts/users/models.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/users/repository.py](../backend/app/accounts/users/repository.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/users/router.py](../backend/app/accounts/users/router.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/accounts/users/service.py](../backend/app/accounts/users/service.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/core/base.py](../backend/app/core/base.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/social/exceptions.py](../backend/app/social/exceptions.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/app/social/models.py](../backend/app/social/models.py) | No substantial | 0.00 | 100% | - |
| [x] | [backend/tests/test_user_schemas.py](../backend/tests/test_user_schemas.py) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/components/profile/ProfileAvatar.tsx](../frontend/src/components/profile/ProfileAvatar.tsx) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/components/profile/ProfileProjects.tsx](../frontend/src/components/profile/ProfileProjects.tsx) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/components/ui/PasswordInput.tsx](../frontend/src/components/ui/PasswordInput.tsx) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/lib/auth.ts](../frontend/src/lib/auth.ts) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/lib/profile-editing.ts](../frontend/src/lib/profile-editing.ts) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/lib/profiles.ts](../frontend/src/lib/profiles.ts) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/lib/token-store.ts](../frontend/src/lib/token-store.ts) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/routes/login.tsx](../frontend/src/routes/login.tsx) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/tests/sample.test.ts](../frontend/tests/sample.test.ts) | No substantial | 0.00 | 100% | - |

## bypameladaniel (12 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [ ] | [frontend/tests/project-resources.test.tsx](../frontend/tests/project-resources.test.tsx) | 50% or more | 0.59 |  | #369 Copilot: assisted implementation and testing (154 lines); #326 Claude Code: plumbing; wrote tests (100 lines); #320 Claude Code: reproduced Figma UI (56 lines) |
| [ ] | [frontend/src/api/resources.ts](../frontend/src/api/resources.ts) | Below 50% | 0.40 |  | #369 Copilot: assisted implementation and testing (22 lines); #326 Claude Code: plumbing; wrote tests (17 lines) |
| [ ] | [frontend/src/components/profile/FollowingPage.tsx](../frontend/src/components/profile/FollowingPage.tsx) | Below 50% | 0.40 |  | #315 Copilot: assisted implementation, debugging, tests (93 lines) |
| [ ] | [frontend/src/routes/profile.$username.following.tsx](../frontend/src/routes/profile.$username.following.tsx) | Below 50% | 0.40 |  | #315 Copilot: assisted implementation, debugging, tests (13 lines) |
| [ ] | [backend/app/projects/resources/router.py](../backend/app/projects/resources/router.py) | Below 50% | 0.39 |  | #369 Copilot: assisted implementation and testing (43 lines); #286 Claude Code: some plumbing; wrote tests (42 lines) |
| [ ] | [frontend/src/lib/follows.ts](../frontend/src/lib/follows.ts) | Below 50% | 0.39 |  | #315 Copilot: assisted implementation, debugging, tests (33 lines); #198 Claude: wrote unit tests; cleaned up code (30 lines) |
| [ ] | [frontend/src/components/projects/resources/ProjectResources.tsx](../frontend/src/components/projects/resources/ProjectResources.tsx) | Below 50% | 0.34 |  | #369 Copilot: assisted implementation and testing (251 lines); #320 Claude Code: reproduced Figma UI (39 lines); #326 Claude Code: plumbing; wrote tests (37 lines) |
| [ ] | [backend/app/social/repository.py](../backend/app/social/repository.py) | Below 50% | 0.21 | 47% | #315 Copilot: assisted implementation, debugging, tests (24 lines) |
| [ ] | [backend/app/projects/updates/router.py](../backend/app/projects/updates/router.py) | Below 50% | 0.16 | 65% | #392 Antigravity/Claude: assisted implementation (23 lines); #364 Copilot: assisted implementation; tests (12 lines); #289 Copilot: assisted implementation; tests (9 lines) |
| [ ] | [backend/app/projects/updates/exceptions.py](../backend/app/projects/updates/exceptions.py) | Below 50% | 0.12 | 69% | #289 Copilot: assisted implementation; tests (6 lines); #364 Copilot: assisted implementation; tests (4 lines) |
| [ ] | [frontend/src/routes/index.tsx](../frontend/src/routes/index.tsx) | No substantial | 0.00 |  | - |
| [ ] | [frontend/tests/projects.test.tsx](../frontend/tests/projects.test.tsx) | No substantial | 0.00 |  | - |

## catalexandre (35 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [ ] | [backend/tests/media/test_kinds.py](../backend/tests/media/test_kinds.py) | 50% or more | 1.00 |  | #286 Claude Code: some plumbing; wrote tests (58 lines); #393 Copilot/Antigravity: assisted implementation; unit tests (6 lines) |
| [ ] | [backend/tests/media/test_uploads.py](../backend/tests/media/test_uploads.py) | 50% or more | 1.00 |  | #286 Claude Code: some plumbing; wrote tests (274 lines); #364 Copilot: assisted implementation; tests (68 lines); #393 Copilot/Antigravity: assisted implementation; unit tests (6 lines) |
| [ ] | [frontend/tests/profile-editors.test.tsx](../frontend/tests/profile-editors.test.tsx) | 50% or more | 1.00 |  | #391 Claude Code: helped UI logic; wrote tests (60 lines) |
| [ ] | [frontend/tests/uploads-api.test.ts](../frontend/tests/uploads-api.test.ts) | 50% or more | 1.00 |  | #326 Claude Code: plumbing; wrote tests (51 lines) |
| [ ] | [backend/tests/projects/resources/test_router.py](../backend/tests/projects/resources/test_router.py) | 50% or more | 0.78 |  | #286 Claude Code: some plumbing; wrote tests (208 lines); #369 Copilot: assisted implementation and testing (118 lines); #377 Claude Code: assisted implementation and tests (4 lines) |
| [ ] | [backend/tests/media/test_processing.py](../backend/tests/media/test_processing.py) | Below 50% | 0.42 |  | #377 Claude Code: assisted implementation and tests (266 lines); #393 Copilot/Antigravity: assisted implementation; unit tests (9 lines) |
| [ ] | [backend/app/media/dependencies.py](../backend/app/media/dependencies.py) | Below 50% | 0.40 |  | #286 Claude Code: some plumbing; wrote tests (10 lines); #377 Claude Code: assisted implementation and tests (7 lines) |
| [ ] | [backend/app/media/enums.py](../backend/app/media/enums.py) | Below 50% | 0.40 |  | #286 Claude Code: some plumbing; wrote tests (9 lines); #377 Claude Code: assisted implementation and tests (2 lines); #393 Copilot/Antigravity: assisted implementation; unit tests (1 lines) |
| [ ] | [backend/app/media/images.py](../backend/app/media/images.py) | Below 50% | 0.40 |  | #377 Claude Code: assisted implementation and tests (102 lines) |
| [ ] | [backend/app/media/kinds.py](../backend/app/media/kinds.py) | Below 50% | 0.40 |  | #286 Claude Code: some plumbing; wrote tests (56 lines); #377 Claude Code: assisted implementation and tests (55 lines); #393 Copilot/Antigravity: assisted implementation; unit tests (9 lines) |
| [ ] | [backend/app/media/processing.py](../backend/app/media/processing.py) | Below 50% | 0.40 |  | #377 Claude Code: assisted implementation and tests (123 lines); #393 Copilot/Antigravity: assisted implementation; unit tests (6 lines) |
| [ ] | [backend/app/media/router.py](../backend/app/media/router.py) | Below 50% | 0.40 |  | #286 Claude Code: some plumbing; wrote tests (68 lines); #377 Claude Code: assisted implementation and tests (13 lines) |
| [ ] | [backend/app/projects/resources/models.py](../backend/app/projects/resources/models.py) | Below 50% | 0.40 |  | #286 Claude Code: some plumbing; wrote tests (25 lines); #369 Copilot: assisted implementation and testing (12 lines) |
| [ ] | [backend/app/projects/resources/repository.py](../backend/app/projects/resources/repository.py) | Below 50% | 0.40 |  | #286 Claude Code: some plumbing; wrote tests (20 lines); #369 Copilot: assisted implementation and testing (19 lines) |
| [ ] | [backend/app/projects/resources/schemas.py](../backend/app/projects/resources/schemas.py) | Below 50% | 0.40 |  | #286 Claude Code: some plumbing; wrote tests (21 lines); #369 Copilot: assisted implementation and testing (17 lines) |
| [ ] | [backend/tests/media/test_images.py](../backend/tests/media/test_images.py) | Below 50% | 0.40 |  | #377 Claude Code: assisted implementation and tests (116 lines) |
| [ ] | [frontend/src/api/uploads.ts](../frontend/src/api/uploads.ts) | Below 50% | 0.40 |  | #326 Claude Code: plumbing; wrote tests (14 lines); #316 Claude Code: planned design; helped write code (12 lines) |
| [ ] | [frontend/src/lib/uploads/api-types.ts](../frontend/src/lib/uploads/api-types.ts) | Below 50% | 0.40 |  | #326 Claude Code: plumbing; wrote tests (11 lines); #316 Claude Code: planned design; helped write code (1 lines) |
| [ ] | [frontend/src/lib/uploads/format.ts](../frontend/src/lib/uploads/format.ts) | Below 50% | 0.40 |  | #326 Claude Code: plumbing; wrote tests (11 lines) |
| [ ] | [backend/app/media/models.py](../backend/app/media/models.py) | Below 50% | 0.39 |  | #286 Claude Code: some plumbing; wrote tests (38 lines) |
| [ ] | [backend/app/media/repository.py](../backend/app/media/repository.py) | Below 50% | 0.39 |  | #286 Claude Code: some plumbing; wrote tests (26 lines); #377 Claude Code: assisted implementation and tests (14 lines); #364 Copilot: assisted implementation; tests (3 lines) |
| [ ] | [backend/app/media/schemas.py](../backend/app/media/schemas.py) | Below 50% | 0.39 |  | #286 Claude Code: some plumbing; wrote tests (33 lines) |
| [ ] | [backend/app/projects/resources/service.py](../backend/app/projects/resources/service.py) | Below 50% | 0.39 |  | #369 Copilot: assisted implementation and testing (56 lines); #286 Claude Code: some plumbing; wrote tests (54 lines); #377 Claude Code: assisted implementation and tests (4 lines) |
| [ ] | [backend/app/projects/resources/dependencies.py](../backend/app/projects/resources/dependencies.py) | Below 50% | 0.34 |  | #286 Claude Code: some plumbing; wrote tests (12 lines); #369 Copilot: assisted implementation and testing (9 lines) |
| [ ] | [frontend/tests/update-edit-delete.test.tsx](../frontend/tests/update-edit-delete.test.tsx) | Below 50% | 0.34 | 65% | #314 Copilot: assisted implementation; wrote tests (65 lines); #391 Claude Code: helped UI logic; wrote tests (24 lines); #285 Copilot: wrote backend filter/sort changes (1 lines) |
| [ ] | [backend/app/media/service.py](../backend/app/media/service.py) | Below 50% | 0.31 |  | #286 Claude Code: some plumbing; wrote tests (129 lines); #377 Claude Code: assisted implementation and tests (83 lines); #388 Copilot: assisted signed URLs; generated tests (61 lines) |
| [ ] | [frontend/tests/update-form.test.ts](../frontend/tests/update-form.test.ts) | Below 50% | 0.25 | 75% | #314 Copilot: assisted implementation; wrote tests (22 lines); #383 Antigravity: assisted components; wrote unit tests (3 lines) |
| [ ] | [backend/app/media/exceptions.py](../backend/app/media/exceptions.py) | Below 50% | 0.24 |  | #286 Claude Code: some plumbing; wrote tests (15 lines) |
| [ ] | [frontend/src/lib/update-form.ts](../frontend/src/lib/update-form.ts) | Below 50% | 0.16 | 50% | #314 Copilot: assisted implementation; wrote tests (44 lines); #383 Antigravity: assisted components; wrote unit tests (6 lines) |
| [ ] | [frontend/src/components/projects/EditUpdateForm.tsx](../frontend/src/components/projects/EditUpdateForm.tsx) | Below 50% | 0.15 | 62% | #383 Antigravity: assisted components; wrote unit tests (40 lines); #392 Antigravity/Claude: assisted implementation (22 lines); #314 Copilot: assisted implementation; wrote tests (6 lines) |
| [ ] | [frontend/src/components/projects/CreateUpdateForm.tsx](../frontend/src/components/projects/CreateUpdateForm.tsx) | Below 50% | 0.11 | 71% | #314 Copilot: assisted implementation; wrote tests (14 lines); #383 Antigravity: assisted components; wrote unit tests (12 lines) |
| [ ] | [frontend/src/components/projects/UpdateFormLayout.tsx](../frontend/src/components/projects/UpdateFormLayout.tsx) | Below 50% | 0.05 | 86% | #314 Copilot: assisted implementation; wrote tests (13 lines); #383 Antigravity: assisted components; wrote unit tests (1 lines) |
| [ ] | [frontend/src/components/projects/UpdateTypePicker.tsx](../frontend/src/components/projects/UpdateTypePicker.tsx) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/routes/add-update.tsx](../frontend/src/routes/add-update.tsx) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/routes/edit-update.tsx](../frontend/src/routes/edit-update.tsx) | No substantial | 0.00 | 100% | - |

## eplxy (11 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [x] | [frontend/src/components/projects/UpdateHistory.tsx](../frontend/src/components/projects/UpdateHistory.tsx) | Below 50% | 0.14 |  | #314 Copilot: assisted implementation; wrote tests (130 lines) |
| [x] | [frontend/src/components/projects/EditProjectForm.tsx](../frontend/src/components/projects/EditProjectForm.tsx) | Below 50% | 0.04 | 36% | #278 Copilot: helped with cancel flow; generated tests (33 lines) |
| [x] | [frontend/src/index.css](../frontend/src/index.css) | No substantial | 0.01 | 99% | #320 Claude Code: reproduced Figma UI (1 lines) |
| [x] | [frontend/src/App.css](../frontend/src/App.css) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/components/ui/HeaderProfileMenu.tsx](../frontend/src/components/ui/HeaderProfileMenu.tsx) | No substantial | 0.00 |  | - |
| [x] | [frontend/src/lib/utils/string-utils.ts](../frontend/src/lib/utils/string-utils.ts) | 50% or more | 0.00 | 100% | Copilot generated the email validation regex (only method in file) |
| [x] | [frontend/src/main.tsx](../frontend/src/main.tsx) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/router.tsx](../frontend/src/router.tsx) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/routes/__root.tsx](../frontend/src/routes/__root.tsx) | No substantial | 0.00 | 100% | - |
| [x] | [frontend/src/routes/register.tsx](../frontend/src/routes/register.tsx) | Below 50% | 0.00 | 82% | Generated `RegistrationCompletedMessage()` |
| [x] | [frontend/vite.config.ts](../frontend/vite.config.ts) | No substantial | 0.00 | 86% | - |

## houda-filali (10 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [x] | [frontend/e2e/fixtures.spec.ts](../frontend/e2e/fixtures.spec.ts) | 50% or more | 1.00 |  | #367 Claude: refined fixtures; drafted example test (25 lines) |
| [x] | [frontend/e2e/fixtures.ts](../frontend/e2e/fixtures.ts) | 50% or more | 1.00 |  | #367 Claude: refined fixtures; drafted example test (109 lines) |
| [x] | [frontend/tests/follows.test.ts](../frontend/tests/follows.test.ts) | 50% or more | 0.96 |  | #198 Claude: wrote unit tests; cleaned up code (22 lines) |
| [x] | [backend/scripts/seed_e2e.py](../backend/scripts/seed_e2e.py) | Below 50% | 0.40 |  | #365 Claude: simplified script and tests (37 lines) |
| [x] | [backend/tests/test_seed_e2e.py](../backend/tests/test_seed_e2e.py) | Below 50% | 0.40 |  | #365 Claude: simplified script and tests (7 lines) |
| [x] | [frontend/e2e/auth/signup-login-logout.spec.ts](../frontend/e2e/auth/signup-login-logout.spec.ts) | Below 50% | 0.40 |  | #389 Claude: corrected/improved test (47 lines) |
| [x] | [frontend/src/components/profile/FollowButton.tsx](../frontend/src/components/profile/FollowButton.tsx) | Below 50% | 0.34 |  | #198 Claude: wrote unit tests; cleaned up code (56 lines) |
| [x] | [frontend/playwright.config.ts](../frontend/playwright.config.ts) | Below 50% | 0.12 |  | #375 Claude/Cursor: helped set up saved sessions (18 lines) |
| [x] | [frontend/e2e/auth/login.spec.ts](../frontend/e2e/auth/login.spec.ts) | Below 50% | 0.00 |  | #266 Claude helped correct and improve the code |
| [x] | [frontend/e2e/smoke.spec.ts](../frontend/e2e/smoke.spec.ts) | Below 50% | 0.00 |  | #266 Claude helped correct and improve the code |

## Lilloush (10 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [ ] | [frontend/src/components/projects/CreateProjectForm.tsx](../frontend/src/components/projects/CreateProjectForm.tsx) | Below 50% | 0.08 | 39% | #278 Copilot: helped with cancel flow; generated tests (47 lines) |
| [ ] | [frontend/src/components/profile/BioEditor.tsx](../frontend/src/components/profile/BioEditor.tsx) | No substantial | 0.01 | 99% | #391 Claude Code: helped UI logic; wrote tests (2 lines) |
| [ ] | [backend/app/accounts/auth/schemas.py](../backend/app/accounts/auth/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/tests/accounts/auth/test_password_change.py](../backend/tests/accounts/auth/test_password_change.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/tests/accounts/users/test_email_change.py](../backend/tests/accounts/users/test_email_change.py) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/components/profile/EmailEditor.tsx](../frontend/src/components/profile/EmailEditor.tsx) | No substantial | 0.00 | 99% | #391 Claude Code: helped UI logic; wrote tests (2 lines) |
| [ ] | [frontend/src/components/profile/PasswordEditor.tsx](../frontend/src/components/profile/PasswordEditor.tsx) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/components/profile/ProfilePictureEditor.tsx](../frontend/src/components/profile/ProfilePictureEditor.tsx) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/components/projects/ProjectPreview.tsx](../frontend/src/components/projects/ProjectPreview.tsx) | No substantial | 0.00 |  | - |
| [ ] | [frontend/tests/project-preview.test.tsx](../frontend/tests/project-preview.test.tsx) | No substantial | 0.00 |  | - |

## manelhellou (12 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [ ] | [frontend/e2e/auth/auth-files.ts](../frontend/e2e/auth/auth-files.ts) | Below 50% | 0.40 |  | #375 Claude/Cursor: helped set up saved sessions (7 lines) |
| [ ] | [frontend/e2e/auth/auth-session.spec.ts](../frontend/e2e/auth/auth-session.spec.ts) | Below 50% | 0.40 |  | #375 Claude/Cursor: helped set up saved sessions (12 lines) |
| [ ] | [frontend/e2e/auth/auth.setup.ts](../frontend/e2e/auth/auth.setup.ts) | Below 50% | 0.40 |  | #375 Claude/Cursor: helped set up saved sessions (30 lines) |
| [ ] | [frontend/e2e/projects/add-update.spec.ts](../frontend/e2e/projects/add-update.spec.ts) | Below 50% | 0.40 |  | #385 Claude: helped write tests (65 lines) |
| [ ] | [frontend/e2e/projects/create-project.spec.ts](../frontend/e2e/projects/create-project.spec.ts) | Below 50% | 0.40 |  | #376 Claude: helped write tests (72 lines) |
| [ ] | [frontend/e2e/projects/edit-update.spec.ts](../frontend/e2e/projects/edit-update.spec.ts) | Below 50% | 0.40 |  | #387 Claude: helped write tests (56 lines) |
| [ ] | [backend/app/accounts/auth/router.py](../backend/app/accounts/auth/router.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/accounts/auth/service.py](../backend/app/accounts/auth/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/tests/accounts/auth/test_login.py](../backend/tests/accounts/auth/test_login.py) | 50% or more | 0.00 | 100% | - |
| [ ] | [backend/tests/accounts/auth/test_registration.py](../backend/tests/accounts/auth/test_registration.py) | 50% or more | 0.00 | 100% | - |
| [ ] | [backend/tests/accounts/auth/test_router.py](../backend/tests/accounts/auth/test_router.py) | 50% or more | 0.00 | 100% | - |
| [ ] | [backend/tests/accounts/auth/test_tokens.py](../backend/tests/accounts/auth/test_tokens.py) | 50% or more | 0.00 | 100% | - |

## mia-moreau (7 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [x] | [frontend/tests/project-status-control.test.tsx](../frontend/tests/project-status-control.test.tsx) | 50% or more | 1.00 |  | #373 Copilot: assisted implementation; generated tests (106 lines) |
| [x] | [frontend/tests/create-project.test.tsx](../frontend/tests/create-project.test.tsx) | 50% or more | 0.97 |  | #278 Copilot: helped with cancel flow; generated tests (202 lines) |
| [x] | [frontend/tests/edit-project.test.tsx](../frontend/tests/edit-project.test.tsx) | 50% or more | 0.97 |  | #278 Copilot: helped with cancel flow; generated tests (162 lines); #279 Codex: generated the test (16 lines) |
| [x] | [frontend/src/components/projects/ProjectArchiveDialog.tsx](../frontend/src/components/projects/ProjectArchiveDialog.tsx) | Below 50% | 0.40 |  | #373 Copilot: assisted implementation; generated tests (54 lines) |
| [x] | [frontend/src/components/projects/ProjectDiscardChangesDialog.tsx](../frontend/src/components/projects/ProjectDiscardChangesDialog.tsx) | Below 50% | 0.40 |  | #278 Copilot: helped with cancel flow; generated tests (58 lines) |
| [x] | [frontend/src/components/projects/ProjectListTabs.tsx](../frontend/src/components/projects/ProjectListTabs.tsx) | Below 50% | 0.40 |  | #373 Copilot: assisted implementation; generated tests (22 lines) |
| [x] | [frontend/src/routes/create-project.tsx](../frontend/src/routes/create-project.tsx) | 50% or more | 0.31 |  | #278 Copilot: generated `ResumeProject()`; generated tests (37 lines) |

## qrs-programmer (75 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [ ] | [backend/tests/projects/updates/helpers.py](../backend/tests/projects/updates/helpers.py) | 50% or more | 1.00 |  | #289 Copilot: assisted implementation; tests (32 lines) |
| [ ] | [backend/tests/projects/updates/test_router_references.py](../backend/tests/projects/updates/test_router_references.py) | 50% or more | 1.00 |  | #289 Copilot: assisted implementation; tests (628 lines) |
| [ ] | [frontend/e2e/projects/update-reference-navigation.spec.ts](../frontend/e2e/projects/update-reference-navigation.spec.ts) | 50% or more | 1.00 |  | #314 Copilot: assisted implementation; wrote tests (83 lines) |
| [ ] | [backend/tests/projects/updates/conftest.py](../backend/tests/projects/updates/conftest.py) | 50% or more | 0.73 |  | #289 Copilot: assisted implementation; tests (140 lines); #377 Claude Code: assisted implementation and tests (11 lines); #364 Copilot: assisted implementation; tests (9 lines) |
| [ ] | [frontend/tests/update-timeline.test.tsx](../frontend/tests/update-timeline.test.tsx) | 50% or more | 0.73 |  | #314 Copilot: assisted implementation; wrote tests (70 lines); #388 Copilot: assisted signed URLs; generated tests (60 lines); #391 Claude Code: helped UI logic; wrote tests (1 lines) |
| [ ] | [frontend/tests/update-create.test.tsx](../frontend/tests/update-create.test.tsx) | 50% or more | 0.68 | 32% | #314 Copilot: assisted implementation; wrote tests (227 lines); #383 Antigravity: assisted components; wrote unit tests (7 lines) |
| [ ] | [backend/tests/projects/updates/test_media.py](../backend/tests/projects/updates/test_media.py) | 50% or more | 0.51 |  | #364 Copilot: assisted implementation; tests (113 lines); #388 Copilot: assisted signed URLs; generated tests (104 lines); #392 Antigravity/Claude: assisted implementation (92 lines) |
| [ ] | [frontend/src/components/projects/UpdateReferenceEditor.tsx](../frontend/src/components/projects/UpdateReferenceEditor.tsx) | Below 50% | 0.40 |  | #314 Copilot: assisted implementation; wrote tests (272 lines) |
| [ ] | [frontend/src/components/projects/update-history-scroll.ts](../frontend/src/components/projects/update-history-scroll.ts) | Below 50% | 0.40 |  | #314 Copilot: assisted implementation; wrote tests (46 lines) |
| [ ] | [frontend/src/components/projects/update-reference-reasons.ts](../frontend/src/components/projects/update-reference-reasons.ts) | Below 50% | 0.40 |  | #314 Copilot: assisted implementation; wrote tests (25 lines) |
| [ ] | [backend/app/projects/updates/enums.py](../backend/app/projects/updates/enums.py) | 50% or more | 0.37 | 32% | #289 Copilot: assisted implementation; tests (10 lines); #285 Copilot: wrote backend filter/sort changes (3 lines) |
| [ ] | [frontend/src/components/projects/UpdateItem.tsx](../frontend/src/components/projects/UpdateItem.tsx) | Below 50% | 0.30 |  | #314 Copilot: assisted implementation; wrote tests (107 lines); #388 Copilot: assisted signed URLs; generated tests (98 lines); #391 Claude Code: helped UI logic; wrote tests (35 lines) |
| [ ] | [backend/app/projects/updates/repository.py](../backend/app/projects/updates/repository.py) | 50% or more | 0.27 | 57% | #289 Copilot: assisted implementation; tests (24 lines); #285 Copilot: wrote backend filter/sort changes (20 lines) |
| [ ] | [backend/app/projects/updates/service.py](../backend/app/projects/updates/service.py) | 50% or more | 0.25 | 39% | #289 Copilot: assisted implementation; tests (129 lines); #392 Antigravity/Claude: assisted implementation (12 lines); #364 Copilot: assisted implementation; tests (11 lines) |
| [ ] | [backend/app/projects/updates/schemas.py](../backend/app/projects/updates/schemas.py) | 50% or more | 0.21 | 47% | #289 Copilot: assisted implementation; tests (24 lines); #392 Antigravity/Claude: assisted implementation (9 lines); #383 Antigravity: assisted components; wrote unit tests (8 lines) |
| [ ] | [backend/app/projects/updates/models.py](../backend/app/projects/updates/models.py) | 50% or more | 0.20 | 43% | #289 Copilot: assisted implementation; tests (44 lines) |
| [ ] | [backend/app/projects/updates/media/router.py](../backend/app/projects/updates/media/router.py) | 50% or more | 0.19 |  | #364 Copilot: assisted implementation; tests (60 lines); #377 Claude Code: assisted implementation and tests (2 lines) |
| [ ] | [backend/app/projects/updates/media/service.py](../backend/app/projects/updates/media/service.py) | 50% or more | 0.17 |  | #364 Copilot: assisted implementation; tests (31 lines); #392 Antigravity/Claude: assisted implementation (13 lines); #388 Copilot: assisted signed URLs; generated tests (7 lines) |
| [ ] | [backend/app/projects/updates/media/repository.py](../backend/app/projects/updates/media/repository.py) | 50% or more | 0.16 |  | #364 Copilot: assisted implementation; tests (12 lines); #392 Antigravity/Claude: assisted implementation (1 lines) |
| [ ] | [backend/app/main.py](../backend/app/main.py) | Below 50% | 0.14 | 61% | #377 Claude Code: assisted implementation and tests (21 lines); #286 Claude Code: some plumbing; wrote tests (2 lines); #315 Copilot: assisted implementation, debugging, tests (2 lines) |
| [ ] | [backend/app/projects/updates/media/schemas.py](../backend/app/projects/updates/media/schemas.py) | 50% or more | 0.11 |  | #388 Copilot: assisted signed URLs; generated tests (9 lines) |
| [ ] | [backend/tests/projects/updates/test_router.py](../backend/tests/projects/updates/test_router.py) | 50% or more | 0.05 | 95% | #289 Copilot: assisted implementation; tests (9 lines) |
| [ ] | [backend/app/core/models_registry.py](../backend/app/core/models_registry.py) | No substantial | 0.02 | 92% | #286 Claude Code: some plumbing; wrote tests (1 lines) |
| [ ] | [backend/app/core/common.py](../backend/app/core/common.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/explore/exceptions.py](../backend/app/discovery/explore/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/explore/models.py](../backend/app/discovery/explore/models.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/explore/repository.py](../backend/app/discovery/explore/repository.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/explore/router.py](../backend/app/discovery/explore/router.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/explore/schemas.py](../backend/app/discovery/explore/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/explore/service.py](../backend/app/discovery/explore/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/feed/exceptions.py](../backend/app/discovery/feed/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/feed/models.py](../backend/app/discovery/feed/models.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/feed/repository.py](../backend/app/discovery/feed/repository.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/feed/router.py](../backend/app/discovery/feed/router.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/feed/schemas.py](../backend/app/discovery/feed/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/discovery/feed/service.py](../backend/app/discovery/feed/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/comments/dependencies.py](../backend/app/feed_items/comments/dependencies.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/comments/exceptions.py](../backend/app/feed_items/comments/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/comments/models.py](../backend/app/feed_items/comments/models.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/comments/repository.py](../backend/app/feed_items/comments/repository.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/comments/router.py](../backend/app/feed_items/comments/router.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/comments/schemas.py](../backend/app/feed_items/comments/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/comments/service.py](../backend/app/feed_items/comments/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/feed_item/exceptions.py](../backend/app/feed_items/feed_item/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/feed_item/schemas.py](../backend/app/feed_items/feed_item/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/feed_item/service.py](../backend/app/feed_items/feed_item/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/knowledge/exceptions.py](../backend/app/knowledge/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/knowledge/models.py](../backend/app/knowledge/models.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/knowledge/repository.py](../backend/app/knowledge/repository.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/knowledge/router.py](../backend/app/knowledge/router.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/knowledge/schemas.py](../backend/app/knowledge/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/knowledge/service.py](../backend/app/knowledge/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/moderation/exceptions.py](../backend/app/moderation/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/moderation/models.py](../backend/app/moderation/models.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/moderation/repository.py](../backend/app/moderation/repository.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/moderation/router.py](../backend/app/moderation/router.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/moderation/schemas.py](../backend/app/moderation/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/moderation/service.py](../backend/app/moderation/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/notifications/exceptions.py](../backend/app/notifications/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/notifications/models.py](../backend/app/notifications/models.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/notifications/repository.py](../backend/app/notifications/repository.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/notifications/router.py](../backend/app/notifications/router.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/notifications/schemas.py](../backend/app/notifications/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/notifications/service.py](../backend/app/notifications/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/tutorials/exceptions.py](../backend/app/projects/tutorials/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/tutorials/models.py](../backend/app/projects/tutorials/models.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/tutorials/repository.py](../backend/app/projects/tutorials/repository.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/tutorials/router.py](../backend/app/projects/tutorials/router.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/tutorials/schemas.py](../backend/app/projects/tutorials/schemas.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/tutorials/service.py](../backend/app/projects/tutorials/service.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/updates/media/dependencies.py](../backend/app/projects/updates/media/dependencies.py) | 50% or more | 0.00 |  | - |
| [ ] | [backend/app/projects/updates/media/models.py](../backend/app/projects/updates/media/models.py) | 50% or more | 0.00 |  | - |
| [ ] | [backend/tests/test_app_structure.py](../backend/tests/test_app_structure.py) | 50% or more | 0.00 | 100% | - |
| [ ] | [frontend/src/components/projects/CategorySelector.tsx](../frontend/src/components/projects/CategorySelector.tsx) | No substantial | 0.00 |  | - |
| [ ] | [frontend/tests/category-selector.test.tsx](../frontend/tests/category-selector.test.tsx) | 50% or more | 0.00 |  | - |

## VictorBruson (75 files)

| OK | File | Draft level | Estimate | Pre-template | Evidence (PR, tool, AI role, lines) |
|---|---|---|---|---|---|
| [ ] | [backend/tests/projects/project/test_banner_service.py](../backend/tests/projects/project/test_banner_service.py) | 50% or more | 1.00 |  | #393 Copilot/Antigravity: assisted implementation; unit tests (237 lines) |
| [ ] | [frontend/src/components/uploads/UploadRow.tsx](../frontend/src/components/uploads/UploadRow.tsx) | 50% or more | 0.99 |  | #320 Claude Code: reproduced Figma UI (82 lines); #326 Claude Code: plumbing; wrote tests (1 lines) |
| [ ] | [frontend/src/components/uploads/UploadDropzone.tsx](../frontend/src/components/uploads/UploadDropzone.tsx) | 50% or more | 0.87 |  | #320 Claude Code: reproduced Figma UI (96 lines); #383 Antigravity: assisted components; wrote unit tests (26 lines) |
| [ ] | [frontend/tests/update-media-attachments.test.tsx](../frontend/tests/update-media-attachments.test.tsx) | 50% or more | 0.80 |  | #383 Antigravity: assisted components; wrote unit tests (276 lines); #392 Antigravity/Claude: assisted implementation (135 lines) |
| [ ] | [backend/app/projects/project/banner_service.py](../backend/app/projects/project/banner_service.py) | Below 50% | 0.40 |  | #393 Copilot/Antigravity: assisted implementation; unit tests (96 lines) |
| [ ] | [frontend/src/api/project-banners.ts](../frontend/src/api/project-banners.ts) | Below 50% | 0.40 |  | #393 Copilot/Antigravity: assisted implementation; unit tests (20 lines) |
| [ ] | [frontend/src/components/projects/BannerEditor.tsx](../frontend/src/components/projects/BannerEditor.tsx) | Below 50% | 0.40 |  | #393 Copilot/Antigravity: assisted implementation; unit tests (336 lines); #429 Claude Code: wrote naming checks (1 lines) |
| [ ] | [frontend/src/components/projects/ProjectBanner.tsx](../frontend/src/components/projects/ProjectBanner.tsx) | Below 50% | 0.40 |  | #393 Copilot/Antigravity: assisted implementation; unit tests (24 lines) |
| [ ] | [frontend/src/components/projects/UpdateMediaAttachments.tsx](../frontend/src/components/projects/UpdateMediaAttachments.tsx) | Below 50% | 0.40 |  | #383 Antigravity: assisted components; wrote unit tests (300 lines); #392 Antigravity/Claude: assisted implementation (89 lines); #388 Copilot: assisted signed URLs; generated tests (3 lines) |
| [ ] | [frontend/src/components/ui/DeleteConfirmationDialog.tsx](../frontend/src/components/ui/DeleteConfirmationDialog.tsx) | Below 50% | 0.40 |  | #392 Antigravity/Claude: assisted implementation (133 lines) |
| [ ] | [frontend/src/components/uploads/FileRow.tsx](../frontend/src/components/uploads/FileRow.tsx) | Below 50% | 0.40 |  | #392 Antigravity/Claude: assisted implementation (56 lines) |
| [ ] | [frontend/src/components/uploads/UploadTile.tsx](../frontend/src/components/uploads/UploadTile.tsx) | Below 50% | 0.40 |  | #383 Antigravity: assisted components; wrote unit tests (153 lines); #392 Antigravity/Claude: assisted implementation (16 lines) |
| [ ] | [frontend/src/lib/uploads/progress.ts](../frontend/src/lib/uploads/progress.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (23 lines) |
| [ ] | [frontend/src/lib/uploads/r2-upload.ts](../frontend/src/lib/uploads/r2-upload.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (49 lines) |
| [ ] | [frontend/src/lib/uploads/types.ts](../frontend/src/lib/uploads/types.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (20 lines) |
| [ ] | [frontend/src/lib/uploads/use-upload-config.ts](../frontend/src/lib/uploads/use-upload-config.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (10 lines) |
| [ ] | [frontend/src/lib/uploads/use-upload-manager.ts](../frontend/src/lib/uploads/use-upload-manager.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (186 lines); #383 Antigravity: assisted components; wrote unit tests (11 lines) |
| [ ] | [frontend/src/lib/uploads/validate.ts](../frontend/src/lib/uploads/validate.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (49 lines); #383 Antigravity: assisted components; wrote unit tests (8 lines) |
| [ ] | [frontend/tests/delete-confirmation-dialog.test.tsx](../frontend/tests/delete-confirmation-dialog.test.tsx) | Below 50% | 0.40 |  | #392 Antigravity/Claude: assisted implementation (74 lines) |
| [ ] | [frontend/tests/r2-upload.test.ts](../frontend/tests/r2-upload.test.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (106 lines) |
| [ ] | [frontend/tests/upload-dropzone.test.tsx](../frontend/tests/upload-dropzone.test.tsx) | Below 50% | 0.40 |  | #320 Claude Code: reproduced Figma UI (47 lines) |
| [ ] | [frontend/tests/upload-manager.test.tsx](../frontend/tests/upload-manager.test.tsx) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (136 lines) |
| [ ] | [frontend/tests/upload-progress.test.ts](../frontend/tests/upload-progress.test.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (43 lines) |
| [ ] | [frontend/tests/upload-validate.test.ts](../frontend/tests/upload-validate.test.ts) | Below 50% | 0.40 |  | #316 Claude Code: planned design; helped write code (87 lines) |
| [ ] | [frontend/src/components/projects/DeleteProjectDialog.tsx](../frontend/src/components/projects/DeleteProjectDialog.tsx) | Below 50% | 0.21 | 48% | #392 Antigravity/Claude: assisted implementation (28 lines) |
| [ ] | [frontend/src/components/projects/ProjectDetail.tsx](../frontend/src/components/projects/ProjectDetail.tsx) | Below 50% | 0.21 | 39% | #393 Copilot/Antigravity: assisted implementation; unit tests (93 lines); #314 Copilot: assisted implementation; wrote tests (8 lines); #320 Claude Code: reproduced Figma UI (1 lines) |
| [ ] | [frontend/src/components/projects/DeleteUpdateDialog.tsx](../frontend/src/components/projects/DeleteUpdateDialog.tsx) | Below 50% | 0.20 | 49% | #392 Antigravity/Claude: assisted implementation (26 lines) |
| [ ] | [backend/tests/projects/project/test_router.py](../backend/tests/projects/project/test_router.py) | Below 50% | 0.18 | 49% | #278 Copilot: helped with cancel flow; generated tests (54 lines) |
| [ ] | [frontend/src/api/updates.ts](../frontend/src/api/updates.ts) | Below 50% | 0.18 | 45% | #383 Antigravity: assisted components; wrote unit tests (22 lines); #314 Copilot: assisted implementation; wrote tests (21 lines); #392 Antigravity/Claude: assisted implementation (18 lines) |
| [ ] | [frontend/src/components/projects/ProjectStatusControl.tsx](../frontend/src/components/projects/ProjectStatusControl.tsx) | Below 50% | 0.14 | 64% | #373 Copilot: assisted implementation; generated tests (39 lines) |
| [ ] | [frontend/src/api/follows.ts](../frontend/src/api/follows.ts) | Below 50% | 0.13 | 67% | #315 Copilot: assisted implementation, debugging, tests (6 lines) |
| [ ] | [backend/app/projects/project/dependencies.py](../backend/app/projects/project/dependencies.py) | Below 50% | 0.12 | 70% | #393 Copilot/Antigravity: assisted implementation; unit tests (13 lines) |
| [ ] | [backend/app/projects/project/router.py](../backend/app/projects/project/router.py) | Below 50% | 0.12 | 61% | #393 Copilot/Antigravity: assisted implementation; unit tests (75 lines) |
| [ ] | [frontend/src/lib/project-status.ts](../frontend/src/lib/project-status.ts) | Below 50% | 0.11 | 73% | #373 Copilot: assisted implementation; generated tests (14 lines) |
| [ ] | [frontend/src/api/models.ts](../frontend/src/api/models.ts) | Below 50% | 0.09 | 74% | #314 Copilot: assisted implementation; wrote tests (3 lines); #315 Copilot: assisted implementation, debugging, tests (2 lines); #326 Claude Code: plumbing; wrote tests (2 lines) |
| [ ] | [frontend/src/temp-mock-data.ts](../frontend/src/temp-mock-data.ts) | Below 50% | 0.09 | 77% | #289 Copilot: assisted implementation; tests (24 lines) |
| [ ] | [frontend/src/routes/view-project.tsx](../frontend/src/routes/view-project.tsx) | Below 50% | 0.07 | 81% | #373 Copilot: assisted implementation; generated tests (10 lines); #314 Copilot: assisted implementation; wrote tests (8 lines) |
| [ ] | [backend/app/projects/project/service.py](../backend/app/projects/project/service.py) | Below 50% | 0.06 | 67% | #393 Copilot/Antigravity: assisted implementation; unit tests (37 lines) |
| [ ] | [backend/app/projects/project/repository.py](../backend/app/projects/project/repository.py) | No substantial | 0.05 | 76% | #393 Copilot/Antigravity: assisted implementation; unit tests (11 lines) |
| [ ] | [frontend/src/api/projects.ts](../frontend/src/api/projects.ts) | Below 50% | 0.05 | 86% | #373 Copilot: assisted implementation; generated tests (9 lines) |
| [ ] | [frontend/src/routes/projects.tsx](../frontend/src/routes/projects.tsx) | No substantial | 0.05 | 84% | #373 Copilot: assisted implementation; generated tests (11 lines) |
| [ ] | [frontend/tests/site-header.test.tsx](../frontend/tests/site-header.test.tsx) | No substantial | 0.05 | 88% | #341 Copilot: fixed one test (13 lines) |
| [ ] | [backend/tests/projects/updates/test_service.py](../backend/tests/projects/updates/test_service.py) | No substantial | 0.04 | 89% | #285 Copilot: wrote backend filter/sort changes (25 lines); #289 Copilot: assisted implementation; tests (2 lines); #392 Antigravity/Claude: assisted implementation (2 lines) |
| [ ] | [backend/app/projects/project/models.py](../backend/app/projects/project/models.py) | No substantial | 0.03 | 76% | #393 Copilot/Antigravity: assisted implementation; unit tests (5 lines) |
| [ ] | [backend/app/projects/project/schemas.py](../backend/app/projects/project/schemas.py) | No substantial | 0.02 | 95% | #393 Copilot/Antigravity: assisted implementation; unit tests (5 lines) |
| [ ] | [.github/workflows/link-pr-to-issue.yml](../.github/workflows/link-pr-to-issue.yml) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/feed_item/enums.py](../backend/app/feed_items/feed_item/enums.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/feed_items/feed_item/models.py](../backend/app/feed_items/feed_item/models.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/project/enums.py](../backend/app/projects/project/enums.py) | No substantial | 0.00 | 50% | - |
| [ ] | [backend/app/projects/project/exceptions.py](../backend/app/projects/project/exceptions.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/app/projects/updates/dependencies.py](../backend/app/projects/updates/dependencies.py) | No substantial | 0.00 | 70% | - |
| [ ] | [backend/scripts/export_openapi.py](../backend/scripts/export_openapi.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/tests/projects/project/test_dependencies.py](../backend/tests/projects/project/test_dependencies.py) | No substantial | 0.00 | 100% | - |
| [ ] | [backend/tests/projects/project/test_service.py](../backend/tests/projects/project/test_service.py) | No substantial | 0.00 | 79% | #393 Copilot/Antigravity: assisted implementation; unit tests (1 lines) |
| [ ] | [frontend/src/api/auth.ts](../frontend/src/api/auth.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/api/client.ts](../frontend/src/api/client.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/api/users.ts](../frontend/src/api/users.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/components/projects/AutosaveIndicator.tsx](../frontend/src/components/projects/AutosaveIndicator.tsx) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/components/projects/ProjectFormFields.tsx](../frontend/src/components/projects/ProjectFormFields.tsx) | No substantial | 0.00 | 96% | - |
| [ ] | [frontend/src/components/projects/TagInput.tsx](../frontend/src/components/projects/TagInput.tsx) | No substantial | 0.00 | 96% | - |
| [ ] | [frontend/src/components/projects/update-types.ts](../frontend/src/components/projects/update-types.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/components/ui/HeaderMobileMenu.tsx](../frontend/src/components/ui/HeaderMobileMenu.tsx) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/components/ui/HeaderSearch.tsx](../frontend/src/components/ui/HeaderSearch.tsx) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/components/ui/SiteHeader.tsx](../frontend/src/components/ui/SiteHeader.tsx) | No substantial | 0.00 | 99% | - |
| [ ] | [frontend/src/components/ui/header.css](../frontend/src/components/ui/header.css) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/lib/autosave.ts](../frontend/src/lib/autosave.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/lib/draft-backup.ts](../frontend/src/lib/draft-backup.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/lib/project-autosave.ts](../frontend/src/lib/project-autosave.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/lib/project-form.ts](../frontend/src/lib/project-form.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/routes/edit-project.tsx](../frontend/src/routes/edit-project.tsx) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/src/routes/explore.tsx](../frontend/src/routes/explore.tsx) | No substantial | 0.00 |  | - |
| [ ] | [frontend/src/routes/home.tsx](../frontend/src/routes/home.tsx) | No substantial | 0.00 |  | - |
| [ ] | [frontend/tests/autosave.test.ts](../frontend/tests/autosave.test.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/tests/project-autosave.test.ts](../frontend/tests/project-autosave.test.ts) | No substantial | 0.00 | 100% | - |
| [ ] | [frontend/tests/project-status.test.ts](../frontend/tests/project-status.test.ts) | No substantial | 0.00 | 100% | - |
