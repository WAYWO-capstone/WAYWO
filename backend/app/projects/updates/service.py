# AI declaration: 50% or more AI-generated
import uuid

from fastapi import BackgroundTasks

from app.core.common import utcnow
from app.media.service import StoredObjectLocation, profile_picture_url
from app.feed_items.comments.exceptions import ProjectCommentsClosedError
from app.feed_items.comments.repository import CommentRow
from app.feed_items.comments.schemas import CommentAuthorRead, CommentRead
from app.feed_items.comments.service import CommentService
from app.media.service import StoredObjectLocation
from app.projects.project.enums import ProjectStatus
from app.projects.project.exceptions import ProjectNotFoundError, ProjectNotOwnedError
from app.projects.project.models import Project
from app.projects.project.repository import ProjectRepository
from app.projects.project.schemas import ProjectAuthorRead
from app.projects.updates.enums import (
    UpdateReferenceDisplayReason,
    UpdateReferenceReason,
    UpdateType,
)
from app.projects.updates.exceptions import (
    DuplicateUpdateReferenceError,
    InvalidUpdateReferenceError,
    InvalidUpdateReferenceTypeError,
    ReferencedUpdateNotFoundError,
    UpdateNotFoundError,
    UpdateNotOwnedError,
)
from app.projects.updates.media.service import UpdateMediaService
from app.projects.updates.models import Update, UpdateReference
from app.projects.updates.repository import UpdateRepository
from app.projects.updates.schemas import (
    UpdateCreate,
    UpdateEdit,
    UpdateListOptions,
    UpdateRead,
    UpdateReferenceCreate,
    UpdateReferenceRead,
)


class UpdateService:
    def __init__(
        self,
        repository: UpdateRepository,
        project_repository: ProjectRepository,
        media_service: UpdateMediaService,
        comment_service: CommentService,
    ):
        self._repo = repository
        self._project_repo = project_repository
        self._media_service = media_service
        self._comments = comment_service

    def create_project_update(
        self,
        project_id: uuid.UUID,
        author_id: uuid.UUID,
        data: UpdateCreate,
    ) -> UpdateRead:
        project = self._project_repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != author_id:
            raise ProjectNotOwnedError(project_id)
        update = Update(
            project_id=project_id,
            author_id=author_id,
            title=data.title,
            body=data.body,
            update_type=data.type,
            # Updates on an archived project keep their intended visibility:
            # the project itself hides them until it is restored.
            public=(
                (project.public or project.status == ProjectStatus.ARCHIVED)
                and data.public is not False
            ),
        )
        references = self._get_referenced_updates(
            project_id, data.references, source_type=data.type
        )
        update.outgoing_references = [
            UpdateReference(
                referenced_update_id=target.id,
                reason=reason,
            )
            for target, reason in references
        ]
        row = self._repo.add(update)
        created = row[0]
        self._attach_media(created, author_id, data.media_upload_ids)
        return self._to_read(row, author_id)

    def edit_project_update(
        self,
        project_id: uuid.UUID,
        update_id: uuid.UUID,
        author_id: uuid.UUID,
        data: UpdateEdit,
    ) -> tuple[UpdateRead, list[StoredObjectLocation]]:
        update = self._get_owned_update(project_id, update_id, author_id)
        values = data.model_dump(exclude_unset=True)
        source_type = values.get("type", update.update_type)
        references_changed = "references" in values
        type_changed = source_type != update.update_type
        resolved_references: list[
            tuple[Update, UpdateReferenceReason]
        ] | None = None

        if references_changed:
            values.pop("references")
            resolved_references = self._get_referenced_updates(
                project_id,
                data.references or [],
                source_type=source_type,
                update_id=update.id,
            )

        if type_changed:
            if not references_changed:
                for reference in update.outgoing_references:
                    self._validate_reference_types(
                        source_type,
                        reference.target.update_type,
                        reference.reason,
                    )

            for reference in update.incoming_references:
                self._validate_reference_types(
                    reference.source.update_type,
                    source_type,
                    reference.reason,
                )

        if resolved_references is not None:
            update.outgoing_references = [
                UpdateReference(
                    referenced_update_id=target.id,
                    reason=reason,
                )
                for target, reason in resolved_references
            ]

        locations = self._delete_media(update, values.pop("deleted_media_ids", ()))
        self._attach_media(update, author_id, values.pop("media_upload_ids", ()))
        for field, value in values.items():
            setattr(update, "update_type" if field == "type" else field, value)
        update.updated_at = utcnow()
        return self._to_read(self._repo.update(update), author_id), locations

    def _delete_media(
        self,
        update: Update,
        media_ids: list[uuid.UUID] | tuple[uuid.UUID, ...],
    ) -> list[StoredObjectLocation]:
        locations: list[StoredObjectLocation] = []
        for media_id in media_ids:
            locations.extend(self._media_service.delete_from_update(update, media_id))
        return locations

    def _attach_media(
        self,
        update: Update,
        author_id: uuid.UUID,
        upload_ids: list[uuid.UUID] | tuple[uuid.UUID, ...],
    ) -> None:
        for upload_id in upload_ids:
            self._media_service.attach_to_update(update, author_id, upload_id)

    def delete_project_update(
        self,
        project_id: uuid.UUID,
        update_id: uuid.UUID,
        author_id: uuid.UUID,
    ) -> list[StoredObjectLocation]:
        update = self._get_owned_update(project_id, update_id, author_id)
        locations = self._media_service.release_for_update(update)
        self._repo.delete(update)
        return locations

    def schedule_asset_cleanup(
        self,
        background_tasks: BackgroundTasks,
        locations: list[StoredObjectLocation],
    ) -> None:
        self._media_service.schedule_asset_cleanup(background_tasks, locations)

    def list_project_updates(
        self,
        project_id: uuid.UUID,
        viewer_id: uuid.UUID | None,
        *,
        options: UpdateListOptions,
    ) -> tuple[list[UpdateRead], int]:
        """Return one page of a project's updates and the total.

        A project the viewer may not see is reported as not found, so its
        existence isn't leaked.
        """
        project = self._project_repo.get(project_id)
        if project is None or not (
            project.public or project.author_id == viewer_id
        ):
            raise ProjectNotFoundError(project_id)

        rows, total = self._repo.list_for_project(
            project_id,
            viewer_id,
            options=options,
        )
        items = [self._to_read(row, viewer_id) for row in rows]
        return items, total

    def list_comments(
        self, update_id: uuid.UUID, viewer_id: uuid.UUID | None
    ) -> list[CommentRead]:
        project = self._get_project_for_update_comments(update_id, viewer_id)
        return [
            self._to_comment_read(row, project.id, viewer_id)
            for row in self._comments.list_comments(update_id)
        ]

    def create_comment(
        self, update_id: uuid.UUID, author_id: uuid.UUID, body: str
    ) -> CommentRead:
        project = self._get_project_for_update_comments(update_id, author_id)
        if not project.accepts_interactions:
            raise ProjectCommentsClosedError("This project does not accept comments")

        row = self._comments.create_comment(update_id, author_id, body)
        return self._to_comment_read(row, project.id, author_id)

    def _get_project_for_update_comments(
        self, update_id: uuid.UUID, viewer_id: uuid.UUID | None
    ) -> Project:
        update = self._repo.get(update_id)
        if update is None:
            raise UpdateNotFoundError(update_id)

        project = self._project_repo.get(update.project_id)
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
    def _to_comment_read(
        row: CommentRow, project_id: uuid.UUID, viewer_id: uuid.UUID | None
    ) -> CommentRead:
        comment, username, profile_picture_link = row
        return CommentRead(
            id=comment.id,
            update_id=comment.feed_item_id,
            project_id=project_id,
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

    def _get_owned_update(
        self,
        project_id: uuid.UUID,
        update_id: uuid.UUID,
        author_id: uuid.UUID,
    ) -> Update:
        update = self._repo.get(update_id)
        if update is None or update.project_id != project_id:
            raise UpdateNotFoundError(update_id)
        if update.author_id != author_id:
            raise UpdateNotOwnedError(update_id)
        return update

    def _get_referenced_updates(
        self,
        project_id: uuid.UUID,
        references: list[UpdateReferenceCreate],
        *,
        source_type: UpdateType,
        update_id: uuid.UUID | None = None,
    ) -> list[tuple[Update, UpdateReferenceReason]]:
        reference_ids = [reference.target_update_id for reference in references]
        seen_ids: set[uuid.UUID] = set()
        for reference_id in reference_ids:
            if reference_id in seen_ids:
                raise DuplicateUpdateReferenceError(reference_id)
            seen_ids.add(reference_id)
            if reference_id == update_id:
                raise InvalidUpdateReferenceError(reference_id)

        updates_by_id = {
            update.id: update for update in self._repo.get_many(reference_ids)
        }
        resolved = []
        for reference in references:
            target = updates_by_id.get(reference.target_update_id)
            if target is None or target.project_id != project_id:
                raise ReferencedUpdateNotFoundError(reference.target_update_id)
            self._validate_reference_types(
                source_type,
                target.update_type,
                reference.reason,
            )
            resolved.append((target, reference.reason))

        if update_id is not None:
            reverse_reference_ids = self._repo.get_reverse_reference_source_ids(
                update_id,
                [target.id for target, _ in resolved],
            )
            for target, _ in resolved:
                if target.id in reverse_reference_ids:
                    raise DuplicateUpdateReferenceError(target.id)

        return resolved

    @staticmethod
    def _validate_reference_types(
        source_type: UpdateType,
        target_type: UpdateType,
        reason: UpdateReferenceReason,
    ) -> None:
        if reason == UpdateReferenceReason.RELATED_TO:
            return
        if (
            source_type != UpdateType.SOLUTION
            or target_type != UpdateType.PROBLEM
        ):
            raise InvalidUpdateReferenceTypeError()

    def _to_read(
        self,
        row: tuple[Update, str | None, str | None],
        viewer_id: uuid.UUID | None,
    ) -> UpdateRead:
        update, username, profile_picture_key = row
        outgoing_reads = [
            UpdateReferenceRead(
                linked_update_id=reference.target.id,
                title=reference.target.title,
                type=reference.target.update_type,
                reason=reference.reason,
            )
            for reference in update.outgoing_references
            if reference.target.public or reference.target.author_id == viewer_id
        ]

        incoming_reads = [
            UpdateReferenceRead(
                linked_update_id=reference.source.id,
                title=reference.source.title,
                type=reference.source.update_type,
                reason=UpdateService._inverse_reason(reference.reason),
            )
            for reference in update.incoming_references
            if reference.source.public or reference.source.author_id == viewer_id
        ]
        media_reads = [
            self._media_service.to_read(media)
            for media in update.media
        ]
        return UpdateRead(
            id=update.id,
            project_id=update.project_id,
            outgoing_references=outgoing_reads,
            incoming_references=incoming_reads,
            media=media_reads,
            author_id=update.author_id,
            title=update.title,
            body=update.body,
            type=update.update_type,
            public=update.public,
            created_at=update.created_at,
            updated_at=update.updated_at,
            author=ProjectAuthorRead(
                username=username or "Unknown creator",
                profile_picture_link=profile_picture_url(profile_picture_key),
            ),
        )

    @staticmethod
    def _inverse_reason(
        reason: UpdateReferenceReason,
    ) -> UpdateReferenceDisplayReason:
        return {
            UpdateReferenceReason.SOLVES: UpdateReferenceDisplayReason.SOLVED_BY,
            UpdateReferenceReason.PARTIALLY_SOLVES: (
                UpdateReferenceDisplayReason.PARTIALLY_SOLVED_BY
            ),
            UpdateReferenceReason.RELATED_TO: UpdateReferenceDisplayReason.RELATED_TO,
        }[reason]
