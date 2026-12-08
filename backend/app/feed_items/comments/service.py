# AI declaration: No substantial AI-generated code
"""Comment business logic."""

import uuid

from app.feed_items.comments.exceptions import (
    InvalidCommentBodyError,
    ProjectCommentsClosedError,
)
from app.feed_items.comments.models import COMMENT_BODY_MAX_LENGTH, Comment
from app.feed_items.comments.repository import CommentRepository, CommentRow
from app.feed_items.comments.schemas import CommentAuthorRead, CommentRead
from app.projects.project.models import Project
from app.projects.project.repository import ProjectRepository
from app.projects.updates.exceptions import UpdateNotFoundError
from app.projects.updates.repository import UpdateRepository


class CommentService:
    def __init__(
        self,
        comments: CommentRepository,
        updates: UpdateRepository,
        projects: ProjectRepository,
    ) -> None:
        self._comments = comments
        self._updates = updates
        self._projects = projects

    def list_comments(
        self, update_id: uuid.UUID, viewer_id: uuid.UUID | None
    ) -> list[CommentRead]:
        self._get_visible_project(update_id, viewer_id)
        return [
            self._to_read(row, viewer_id)
            for row in self._comments.list_top_level(update_id)
        ]

    def create_comment(
        self, update_id: uuid.UUID, author_id: uuid.UUID, body: str
    ) -> CommentRead:
        project = self._get_visible_project(update_id, author_id)
        if not project.accepts_interactions:
            raise ProjectCommentsClosedError("This project does not accept comments")
        if not body.strip():
            raise InvalidCommentBodyError("Comment body cannot be blank")
        if len(body) > COMMENT_BODY_MAX_LENGTH:
            raise InvalidCommentBodyError(
                f"Comment body cannot exceed {COMMENT_BODY_MAX_LENGTH} characters"
            )
        if "\x00" in body:
            raise InvalidCommentBodyError("Comment body cannot contain null characters")

        row = self._comments.add(
            Comment(update_id=update_id, project_id=project.id, author_id=author_id, body=body)
        )
        return self._to_read(row, author_id)

    def _get_visible_project(
        self, update_id: uuid.UUID, viewer_id: uuid.UUID | None
    ) -> Project:
        update = self._updates.get(update_id)
        if update is None:
            raise UpdateNotFoundError(update_id)

        project = self._projects.get(update.project_id)
        if project is None:
            raise UpdateNotFoundError(update_id)
        if viewer_id is not None and project.author_id == viewer_id:
            return project
        if not project.accepts_interactions or (
            not update.public and (viewer_id is None or update.author_id != viewer_id)
        ):
            raise UpdateNotFoundError(update_id)
        return project

    @staticmethod
    def _to_read(row: CommentRow, viewer_id: uuid.UUID | None) -> CommentRead:
        comment, username, profile_picture_link = row
        return CommentRead(
            id=comment.id,
            update_id=comment.update_id,
            project_id=comment.project_id,
            author_id=comment.author_id,
            body=comment.body,
            created_at=comment.created_at,
            is_mine=comment.author_id == viewer_id,
            author=CommentAuthorRead(
                id=comment.author_id,
                username=username,
                profile_picture_link=profile_picture_link,
            ),
        )
