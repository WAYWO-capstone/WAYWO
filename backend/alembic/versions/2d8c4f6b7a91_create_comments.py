"""Create comments for feed items.

Revision ID: 2d8c4f6b7a91
Revises: f3a8b2d91c64
"""

import sqlalchemy as sa

from alembic import op

revision = "2d8c4f6b7a91"
down_revision = "f3a8b2d91c64"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "comments",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "feed_item_id", sa.Uuid(),
            sa.ForeignKey("feed_items.id", ondelete="CASCADE"), nullable=False,
        ),
        sa.Column("parent_id", sa.Uuid(), sa.ForeignKey("comments.id", ondelete="CASCADE")),
        sa.Column(
            "author_id", sa.Uuid(),
            sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False,
        ),
        sa.Column("body", sa.String(2000), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False,
        ),
    )
    op.create_index(
        "ix_comments_feed_item_parent_created",
        "comments",
        ["feed_item_id", "parent_id", "created_at", "id"],
    )
    op.create_index("ix_comments_parent_id", "comments", ["parent_id"])
    op.create_index("ix_comments_author_id", "comments", ["author_id"])


def downgrade() -> None:
    op.drop_table("comments")
