# AI declaration: 50% or more AI-generated
"""Comment operations for a feed item authorized by the caller."""

import uuid

from app.feed_items.comments.exceptions import InvalidCommentBodyError
from app.feed_items.comments.models import COMMENT_BODY_MAX_LENGTH, Comment
from app.feed_items.comments.repository import CommentRepository, CommentRow


class CommentService:
    def __init__(self, comments: CommentRepository) -> None:
        self._comments = comments

    def list_comments(self, feed_item_id: uuid.UUID) -> list[CommentRow]:
        return self._comments.list_top_level(feed_item_id)

    def create_comment(
        self, feed_item_id: uuid.UUID, author_id: uuid.UUID, body: str
    ) -> CommentRow:
        if not body.strip():
            raise InvalidCommentBodyError("Comment body cannot be blank")
        if len(body) > COMMENT_BODY_MAX_LENGTH:
            raise InvalidCommentBodyError(
                f"Comment body cannot exceed {COMMENT_BODY_MAX_LENGTH} characters"
            )
        if "\x00" in body:
            raise InvalidCommentBodyError("Comment body cannot contain null characters")

        return self._comments.add(
            Comment(feed_item_id=feed_item_id, author_id=author_id, body=body)
        )
