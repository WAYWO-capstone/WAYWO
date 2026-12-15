# AI declaration: Below 50% AI-generated
import uuid
from datetime import datetime, timezone

from app.media.dependencies import get_object_storage
from app.media.service import (
    ObjectStorage,
    StoredObjectLocation,
    UploadService,
    profile_picture_url,
)
from app.projects.project.banner_service import project_banner_read
from app.projects.project.enums import PUBLISHED_STATUSES, ProjectStatus
from app.projects.project.exceptions import (
    CategoryNotFoundError,
    InvalidProjectStatusTransitionError,
    ProjectNotFoundError,
    ProjectNotOwnedError,
)
from app.projects.project.models import Project
from app.projects.project.repository import ProjectRepository
from app.projects.project.schemas import (
    ProjectCreate,
    ProjectRead,
    ProjectStatusUpdate,
    ProjectUpdate,
)


class ProjectService:
    def __init__(self, repository: ProjectRepository):
        self._repo = repository

    def list_categories(self):
        return self._repo.list_categories()

    def get_project_for_view(
        self,
        project_id: uuid.UUID,
        viewer_id: uuid.UUID | None = None,
        storage: ObjectStorage | None = None,
    ):
        result = self._repo.get_with_author(project_id)
        if result is None:
            raise ProjectNotFoundError(project_id)

        project, username, profile_picture_key = result
        is_owner = viewer_id is not None and project.author_id == viewer_id
        if not project.public and not is_owner:
            raise ProjectNotFoundError(project_id)

        project_data = ProjectRead.model_validate(project).model_dump()
        project_data["author"] = {
            "username": username or "Unknown creator",
            "profile_picture_link": profile_picture_url(profile_picture_key),
        }
        project_data["is_owner"] = is_owner
        if project.banner_file_asset_id is not None:
            asset = self._repo.get_file_asset(project.banner_file_asset_id)
            banner = project_banner_read(
                project, asset, storage or get_object_storage()
            )
            project_data["banner"] = banner.model_dump() if banner is not None else None
        else:
            project_data["banner"] = None
        return project_data

    def list_private_drafts(self, author_id: uuid.UUID) -> list[Project]:
        return self._repo.list_private_drafts(author_id)

    def list_published_by_author(self, author_id: uuid.UUID) -> list[Project]:
        return self._repo.list_published_by_author(author_id)

    def list_archived_by_author(self, author_id: uuid.UUID) -> list[Project]:
        return self._repo.list_archived_by_author(author_id)

    def create_project(self, author_id: uuid.UUID, data: ProjectCreate) -> Project:
        category = self._repo.get_category(data.category_id)
        if category is None:
            raise CategoryNotFoundError(data.category_id)

        tags = self._repo.get_or_create_tags(data.tags)

        # New projects always start as private drafts; publishing is a later step.
        project = Project(
            author_id=author_id,
            title=data.title,
            summary=data.summary,
            description=data.description,
            status=ProjectStatus.DRAFT,
            public=False,
            category=category,
            tags=tags,
        )
        return self._repo.add(project)

    def delete_project(
        self,
        project_id: uuid.UUID,
        author_id: uuid.UUID,
        upload_service: UploadService | None = None,
    ) -> list[StoredObjectLocation]:
        project = self._repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != author_id:
            raise ProjectNotOwnedError(project_id)

        locations: list[StoredObjectLocation] = []
        if project.banner_file_asset_id is not None:
            if upload_service is None:
                raise RuntimeError(
                    "Upload service is required to delete project banner"
                )
            asset = self._repo.get_file_asset(project.banner_file_asset_id)
            project.banner_file_asset_id = None
            self._repo.update(project)
            if asset is not None:
                locations.extend(upload_service.delete_asset(asset))
        self._repo.delete(project)
        return locations

    def update_project(
        self, project_id: uuid.UUID, author_id: uuid.UUID, data: ProjectUpdate
    ) -> Project:
        project = self._repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != author_id:
            raise ProjectNotOwnedError(project_id)

        self._apply_project_changes(project, data)
        return self._repo.update(project)

    def autosave_project(
        self, project_id: uuid.UUID, author_id: uuid.UUID, data: ProjectUpdate
    ) -> Project:
        project = self._repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != author_id:
            raise ProjectNotOwnedError(project_id)
        if project.status != ProjectStatus.DRAFT or project.public:
            raise InvalidProjectStatusTransitionError(
                project_id, "must be a private draft to autosave"
            )

        self._apply_project_changes(project, data)
        project.last_autosaved_at = datetime.now(timezone.utc)
        return self._repo.update(project)

    def _apply_project_changes(self, project: Project, data: ProjectUpdate) -> None:
        changes = data.model_dump(exclude_unset=True)
        if "category_id" in changes:
            category = self._repo.get_category(changes["category_id"])
            if category is None:
                raise CategoryNotFoundError(changes["category_id"])
            project.category = category
            changes.pop("category_id")
        if "tags" in changes:
            project.tags = self._repo.get_or_create_tags(changes.pop("tags"))
        for field, value in changes.items():
            setattr(project, field, value)

    def save_draft(
        self, project_id: uuid.UUID, author_id: uuid.UUID, data: ProjectUpdate
    ) -> Project:
        project = self._repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != author_id:
            raise ProjectNotOwnedError(project_id)
        if project.status != ProjectStatus.DRAFT or project.public:
            raise InvalidProjectStatusTransitionError(
                project_id, "must be a private draft to save as a draft"
            )

        self._apply_project_changes(project, data)
        return self._repo.update(project)

    def update_status(
        self,
        project_id: uuid.UUID,
        author_id: uuid.UUID,
        data: ProjectStatusUpdate,
    ) -> Project:
        project = self._repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != author_id:
            raise ProjectNotOwnedError(project_id)
        if project.status == ProjectStatus.ARCHIVED:
            raise InvalidProjectStatusTransitionError(
                project_id, "must be restored before its status can change"
            )
        if project.status == ProjectStatus.DRAFT or not project.public:
            raise InvalidProjectStatusTransitionError(
                project_id, "must be published before its status can change"
            )

        project.status = data.status
        project.completed_at = (
            datetime.now(timezone.utc)
            if data.status == ProjectStatus.COMPLETED
            else None
        )
        return self._repo.update(project)

    def publish_project(
        self, project_id: uuid.UUID, author_id: uuid.UUID
    ) -> Project:
        project = self._repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != author_id:
            raise ProjectNotOwnedError(project_id)
        if project.status != ProjectStatus.DRAFT or project.public:
            raise InvalidProjectStatusTransitionError(
                project_id, "is already published"
            )

        now = datetime.now(timezone.utc)
        project.status = ProjectStatus.ACTIVE
        project.public = True
        project.published_at = now
        project.completed_at = None
        return self._repo.update(project)

    def archive_project(
        self, project_id: uuid.UUID, author_id: uuid.UUID
    ) -> Project:
        """Hide a published project from everyone but its owner.

        Its publication dates are kept so it can be restored as it was.
        """
        project = self._get_owned_project(project_id, author_id)
        if project.status not in PUBLISHED_STATUSES or not project.public:
            raise InvalidProjectStatusTransitionError(
                project_id,
                "only active or completed published projects can be archived",
            )

        project.status = ProjectStatus.ARCHIVED
        project.public = False
        project.archived_at = datetime.now(timezone.utc)
        return self._repo.update(project)

    def restore_project(
        self, project_id: uuid.UUID, author_id: uuid.UUID
    ) -> Project:
        """Publish an archived project again, with the status it had before."""
        project = self._get_owned_project(project_id, author_id)
        if project.status != ProjectStatus.ARCHIVED:
            raise InvalidProjectStatusTransitionError(
                project_id, "only archived projects can be restored"
            )

        project.status = (
            ProjectStatus.COMPLETED
            if project.completed_at is not None
            else ProjectStatus.ACTIVE
        )
        project.public = True
        project.archived_at = None
        return self._repo.update(project)

    def _get_owned_project(
        self, project_id: uuid.UUID, author_id: uuid.UUID
    ) -> Project:
        project = self._repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != author_id:
            raise ProjectNotOwnedError(project_id)
        return project
