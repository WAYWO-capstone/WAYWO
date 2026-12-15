# Usability session setup

Reset the isolated staging database before a session so every tester starts
from the same seed. From `backend/`, configure the staging database name,
staging R2 credentials/buckets, and secure account passwords in the environment,
then run:

```powershell
alembic upgrade head
python -m scripts.seed_demo validate
python -m scripts.seed_demo reset
```

| Account | Password | Session tasks |
|---|---|---|
| `demo_maker` | `WAYWO_DEMO_MAKER_PASSWORD` from the staging secret store | Open existing projects, edit a project, post an update, and respond to discussion where the current UI supports it |
| `demo_newuser` | `WAYWO_DEMO_NEWUSER_PASSWORD` from the staging secret store | Explore projects, inspect a timeline, and follow a creator |
| `demo_admin` | Not available | Deferred: there is no admin role or moderation implementation yet |

Never paste staging password values into this tracked guide or use these shared
accounts for personal data. After the session, either leave the stable staging
seed in place or run the guarded `reset` before the next session.

Suggested observations:

1. As `demo_newuser`, find an active project, review its update timeline and
   downloads, then follow its creator.
2. As `demo_maker`, edit one of the maker's existing projects, post a progress
   update, and respond to a comment if reply support is available in the build.
3. Compare active and completed projects and note whether explore pagination
   and newest sorting expose both recent and older activity.

The seeded owner replies are stored in the database, but may not be visible
until comment-reply support is implemented.
