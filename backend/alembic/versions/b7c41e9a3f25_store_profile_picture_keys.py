"""store profile picture keys instead of links

Revision ID: b7c41e9a3f25
Revises: f3a8b2d91c64
"""

import os
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "b7c41e9a3f25"
down_revision: str | Sequence[str] | None = "f3a8b2d91c64"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "profiles",
        "profile_picture_link",
        new_column_name="profile_picture_key",
    )
    # {base}/profile-pictures/{user_id}.{ext}?v={timestamp}
    #   -> profile-pictures/{user_id}.{ext}
    op.execute(
        """
        UPDATE profiles
        SET profile_picture_key = split_part(
            substring(
                profile_picture_key
                FROM position('profile-pictures/' IN profile_picture_key)
            ),
            '?',
            1
        )
        WHERE position('profile-pictures/' IN profile_picture_key) > 0
        """
    )
    # A link that isn't to our bucket has no key to keep.
    op.execute(
        """
        UPDATE profiles
        SET profile_picture_key = NULL
        WHERE position('profile-pictures/' IN profile_picture_key) = 0
        """
    )


def downgrade() -> None:
    base_url = os.getenv("R2_PUBLIC_BASE_URL")
    if not base_url:
        raise RuntimeError(
            "R2_PUBLIC_BASE_URL must be set to turn profile picture keys back into links"
        )
    op.execute(
        sa.text(
            """
            UPDATE profiles
            SET profile_picture_key = :base || '/' || profile_picture_key
            WHERE profile_picture_key IS NOT NULL
            """
        ).bindparams(base=base_url.rstrip("/"))
    )
    op.alter_column(
        "profiles",
        "profile_picture_key",
        new_column_name="profile_picture_link",
    )
