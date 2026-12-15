# Demo data

The demo seed creates 12 curated projects from `projects.json` and 28 generated
projects, 40 users (including `demo_maker` and `demo_newuser`), project updates,
contextual comments and owner replies, creator follows, initials avatars, and
Markdown build-note downloads. It uses registration/project/update/comment
validation and the existing signed R2 upload, completion, and image processing
services. IDs in the `@demo.waywo` email domain identify the data for cleanup.

## Required media placeholders

The project JSON references 48 update photos. They are intentionally not
included: the team must supply approved, free-license photo files and complete
`assets/credits.json` with the original source URL, creator, and license for
each file. `assets/README.md` describes the expected paths and credit format.
The seed command refuses to proceed with missing media or attribution. The
downloadable Markdown notes and profile avatars are generated locally.

## Commands

Run all commands from `backend/`, after configuring `.env` and applying
migrations with `alembic upgrade head`:

```powershell
python -m scripts.seed_demo validate --data-only
python -m scripts.seed_demo validate
python -m scripts.seed_demo seed
python -m scripts.seed_demo reset
python -m scripts.seed_demo cleanup
```

`validate --data-only` checks the curated JSON without requiring credentials or
cloud access. Full validation lists missing photo files and credit records.
`seed` adds data and never applies migrations. It is idempotent when the full
seed is already present; a partial seed is an error and must be reviewed.
`reset` removes only rows and storage objects owned by `@demo.waywo` accounts,
then reseeds; it is staging-only. `cleanup` removes the same demo-owned data
without reseeding and can be used before a real launch after explicit approval.

The target database name, host, and port must match explicit environment
variables. Set `WAYWO_SEED_TARGET=staging` and `WAYWO_STAGING_DATABASE_NAME`,
`WAYWO_STAGING_DATABASE_HOST`, and `WAYWO_STAGING_DATABASE_PORT` to the exact
staging endpoint. `WAYWO_STAGING_R2_ACCOUNT_ID`, `WAYWO_STAGING_R2_PUBLIC_BUCKET`, and
`WAYWO_STAGING_R2_PRIVATE_BUCKET` must also match the configured R2 buckets.
Also set staging-only login secrets
`WAYWO_DEMO_MAKER_PASSWORD` and `WAYWO_DEMO_NEWUSER_PASSWORD`. Reset additionally
requires `WAYWO_ALLOW_STAGING_RESET=YES_I_INTEND_TO_WIPE_DEMO_ROWS`; cleanup
requires `WAYWO_ALLOW_STAGING_CLEANUP=I_APPROVE_DEMO_CLEANUP`.

Production is not resettable. Production seeding requires
`WAYWO_SEED_TARGET=production`, exact production database name/host/port
variables, and matching `WAYWO_PRODUCTION_R2_ACCOUNT_ID`,
`WAYWO_PRODUCTION_R2_PUBLIC_BUCKET` and
`WAYWO_PRODUCTION_R2_PRIVATE_BUCKET` values. It also requires
`WAYWO_ALLOW_PRODUCTION_SEED=I_HAVE_BACKED_UP_AND_APPROVED`; production cleanup
requires `WAYWO_ALLOW_PRODUCTION_CLEANUP=I_APPROVE_DEMO_CLEANUP`. Only use those
confirmation variables after an approved change and verified backup. A separate
production R2 configuration and a verified deployment procedure are still
required; no production migration or seed has been run from this repository.

## Known feature gaps

- The backend has no likes model or API, so this seed cannot create likes or
  populate likes-based trending.
- `demo_admin` is deferred until the app has an admin role and moderation flow.
- Replies are stored with `parent_id`, but the current comment API returns
  top-level comments only. Reply display/testing needs the reply feature.
- Use the usability guide at `USABILITY_TEST.md`. Passwords are intentionally
  placeholders there; keep actual values in the staging secret store.
