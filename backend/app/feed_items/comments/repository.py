# AI declaration: 50% or more AI-generated
"""Data access for comments."""

import uuid
from typing import cast

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.accounts.users.models import Profile, User
from app.feed_items.comments.models import Comment

CommentRow = tuple[Comment, str, str | None]


class CommentRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, comment: Comment) -> CommentRow:
        self._session.add(comment)
        self._session.flush()
        row = self._session.execute(
            self._with_author().where(Comment.id == comment.id)
        ).one()
        return cast(CommentRow, row)

    def list_top_level(self, feed_item_id: uuid.UUID) -> list[CommentRow]:
        rows = self._session.execute(
            self._with_author()
            .where(Comment.feed_item_id == feed_item_id, Comment.parent_id.is_(None))
            .order_by(Comment.created_at, Comment.id)
        ).all()
        return cast(list[CommentRow], list(rows))

    @staticmethod
    def _with_author():
        return (
            select(Comment, User.username, Profile.profile_picture_link)
            .join(User, User.id == Comment.author_id)
            .outerjoin(Profile, Profile.user_id == User.id)
        )
