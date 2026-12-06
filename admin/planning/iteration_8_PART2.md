# Milestone
iteration 8 (release 2)

# US-34: Save Projects

**User Story:** As a user, I want to save projects so that I can easily return to them later.

## Story Details

**Story points**
5 SP

**Priority**
High — saving projects is the foundation for US-36 (Organize Saved Projects) and US-37 (Search Saved Projects).

**Risk**
Depends on authentication and the project visibility rules. A project must not be saved twice by the same user, so a uniqueness rule is needed at the database level. The team must decide what happens to a saved project if it is later deleted or made private; this plan assumes it is hidden from the saved list. US-36 and US-37 depend on this functionality.

## References

- Related stories: US-05, US-36, US-37

## Unit Tests

- Verify that an authenticated user can save a project.
- Verify that the saved project appears in the user's saved projects.
- Verify that the user can remove a saved project.
- Verify that saving the same project twice does not create a duplicate.
- Verify that guests and unauthenticated users cannot save projects.
- Verify that deleted or private projects are not shown in another user's saved list.

# Acceptance Criteria

- [ ] Authenticated user can save a project.
- [ ] Saved project appears in the user's saved projects.
- [ ] User can remove a saved project.
- [ ] A project cannot appear multiple times in the user's saved projects.

**Labels:** `discovery`

---

# US-35: Follow Projects

**User Story:** As a user, I want to follow projects so that I can keep up with their progress.

## Story Details

**Story points**
5 SP

**Priority**
Medium — following projects lets users keep up with progress and is used by project notifications in US-07.

**Risk**
Depends on the follow model from US-06 (Follow a Creator). Both stories should share one follow model so follows and notifications behave the same way for creators and projects. A project must not be followed twice by the same user.

## References

- Related stories: US-06, US-07

## Unit Tests

- Verify that an authenticated user can follow a project.
- Verify that the user can unfollow a project.
- Verify that following the same project twice does not create a duplicate.
- Verify that guests and unauthenticated users cannot follow projects.
- Verify that the followed projects list only includes projects the user follows and can view.
- Verify that the UI shows the correct follow status.

# Acceptance Criteria

- [ ] Authenticated user can follow a project.
- [ ] User can unfollow a project.
- [ ] Follow status is visible to the user.
- [ ] User can access a list of projects they follow.

**Labels:** `discovery`

---

## Cross-Story Dependencies

- **US-34** is the foundation for saved projects, used by US-36 and US-37 in iteration 10.
- **US-35** extends the follow model from US-06 to projects and feeds project notifications in US-07.

## Planning Notes

- Estimates are ideal task hours, not elapsed calendar time.
- Task story points add up to each user story's story points.
- Task labels include the work type, `discovery`, and a story-point label. The point labels correspond to the team's scale: 1 SP = 2 hours, 2 SP = 4 hours, 3 SP = 6 hours, 5 SP = 10 hours, and 8 SP = 16 hours. Task estimates are kept to the available 2-, 4-, 6-, 10-, or 16-hour increments.
- Apply `discovery` alongside each task-type label so issues can be filtered by epic and work type.
- Create acceptance-test issues for each user story using the repository's existing automation and naming convention.
- This file does not assign GitHub issue numbers; let GitHub assign them when the issues are created.
