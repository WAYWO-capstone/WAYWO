"""add the update media upload kind

Revision ID: c79cc6186fc6
Revises: f17a9d2c4b60
"""

from collections.abc import Sequence

from alembic import op

revision: str = "c79cc6186fc6"
down_revision: str | Sequence[str] | None = "f17a9d2c4b60"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# The kind column is a VARCHAR whose allowed values are enforced by this
# CHECK constraint (SQLAlchemy names it after the enum).
CONSTRAINT = "upload_kind"


def upgrade() -> None:
    op.drop_constraint(CONSTRAINT, "file_assets", type_="check")
    op.create_check_constraint(
        CONSTRAINT,
        "file_assets",
        "kind IN ('PICTURE', 'RESOURCE', 'UPDATE_MEDIA')",
    )


def downgrade() -> None:
    # Update media is stored in the same bucket as resources, so it stays
    # readable. Processed images keep only their WebP variants, which nothing
    # reads after a downgrade.
    op.execute(
        "UPDATE file_assets SET kind = 'RESOURCE' WHERE kind = 'UPDATE_MEDIA'"
    )
    op.drop_constraint(CONSTRAINT, "file_assets", type_="check")
    op.create_check_constraint(
        CONSTRAINT,
        "file_assets",
        "kind IN ('PICTURE', 'RESOURCE')",
    )
