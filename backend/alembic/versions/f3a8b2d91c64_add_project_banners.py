"""add project banners

Revision ID: f3a8b2d91c64
Revises: c79cc6186fc6
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "f3a8b2d91c64"
down_revision: str | Sequence[str] | None = "c79cc6186fc6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "projects",
        sa.Column("banner_file_asset_id", sa.Uuid(), nullable=True),
    )
    op.add_column("projects", sa.Column("banner_crop_x", sa.Float(), nullable=True))
    op.add_column("projects", sa.Column("banner_crop_y", sa.Float(), nullable=True))
    op.add_column("projects", sa.Column("banner_crop_width", sa.Float(), nullable=True))
    op.add_column(
        "projects", sa.Column("banner_crop_height", sa.Float(), nullable=True)
    )
    op.create_foreign_key(
        "fk_projects_banner_file_asset_id_file_assets",
        "projects",
        "file_assets",
        ["banner_file_asset_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_unique_constraint(
        "uq_projects_banner_file_asset_id",
        "projects",
        ["banner_file_asset_id"],
    )
    op.drop_constraint("upload_kind", "file_assets", type_="check")
    op.create_check_constraint(
        "upload_kind",
        "file_assets",
        "kind IN ('PICTURE', 'RESOURCE', 'UPDATE_MEDIA', 'PROJECT_BANNER')",
    )


def downgrade() -> None:
    op.execute("UPDATE file_assets SET kind = 'PICTURE' WHERE kind = 'PROJECT_BANNER'")
    op.drop_constraint("upload_kind", "file_assets", type_="check")
    op.create_check_constraint(
        "upload_kind",
        "file_assets",
        "kind IN ('PICTURE', 'RESOURCE', 'UPDATE_MEDIA')",
    )
    op.drop_constraint("uq_projects_banner_file_asset_id", "projects", type_="unique")
    op.drop_constraint(
        "fk_projects_banner_file_asset_id_file_assets",
        "projects",
        type_="foreignkey",
    )
    op.drop_column("projects", "banner_crop_height")
    op.drop_column("projects", "banner_crop_width")
    op.drop_column("projects", "banner_crop_y")
    op.drop_column("projects", "banner_crop_x")
    op.drop_column("projects", "banner_file_asset_id")
