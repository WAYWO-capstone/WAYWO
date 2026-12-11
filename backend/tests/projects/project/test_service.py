# AI declaration: No substantial AI-generated code
import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from app.media.service import profile_picture_url
from app.projects.project.enums import ProjectStatus
from app.projects.project.exceptions import (
    CategoryNotFoundError,
    InvalidProjectStatusTransitionError,
    ProjectNotFoundError,
    ProjectNotOwnedError,
)
from app.projects.project.models import Category, Project
from app.projects.project.repository import ProjectRepository
from app.projects.project.schemas import ProjectCreate, ProjectStatusUpdate, ProjectUpdate
from app.projects.project.service import ProjectService


@pytest.fixture
def repository() -> MagicMock:
    repo = MagicMock(spec=ProjectRepository)
    # By default, the repository persists and returns whatever it is given.
    repo.add.side_effect = lambda project: project
    return repo


@pytest.fixture
def service(repository: MagicMock) -> ProjectService:
    return ProjectService(repository)


@pytest.fixture
def author_id() -> uuid.UUID:
    return uuid.uuid4()


@pytest.fixture
def project_data() -> ProjectCreate:
    return ProjectCreate(
        title="My Project",
        summary="A short summary",
        description="A much longer description of the project.",
        category_id=uuid.uuid4(),
        tags=["python", "fastapi"],
    )


class TestCreateProject:
    def test_returns_project_with_provided_fields(
        self, service, repository, author_id, project_data
    ):
        category = MagicMock(name="category")
        tags = [MagicMock(name="tag1"), MagicMock(name="tag2")]
        repository.get_category.return_value = category
        repository.get_or_create_tags.return_value = tags

        project = service.create_project(author_id, project_data)

        assert isinstance(project, Project)
        assert project.author_id == author_id
        assert project.title == project_data.title
        assert project.summary == project_data.summary
        assert project.description == project_data.description
        assert project.category is category
        assert project.tags == tags

    def test_new_project_is_private_draft(
        self, service, repository, author_id, project_data
    ):
        repository.get_category.return_value = MagicMock()
        repository.get_or_create_tags.return_value = []

        project = service.create_project(author_id, project_data)

        assert project.status == ProjectStatus.DRAFT
        assert project.public is False

    def test_looks_up_category_by_id(
        self, service, repository, author_id, project_data
    ):
        repository.get_category.return_value = MagicMock()
        repository.get_or_create_tags.return_value = []

        service.create_project(author_id, project_data)

        repository.get_category.assert_called_once_with(project_data.category_id)

    def test_gets_or_creates_tags_from_data(
        self, service, repository, author_id, project_data
    ):
        repository.get_category.return_value = MagicMock()
        repository.get_or_create_tags.return_value = []

        service.create_project(author_id, project_data)

        repository.get_or_create_tags.assert_called_once_with(project_data.tags)

    def test_persists_project_and_returns_repository_result(
        self, service, repository, author_id, project_data
    ):
        repository.get_category.return_value = MagicMock()
        repository.get_or_create_tags.return_value = []
        persisted = MagicMock(name="persisted_project")
        repository.add.side_effect = None
        repository.add.return_value = persisted

        result = service.create_project(author_id, project_data)

        repository.add.assert_called_once()
        added = repository.add.call_args.args[0]
        assert isinstance(added, Project)
        assert added.author_id == author_id
        assert result is persisted

    def test_raises_when_category_not_found(
        self, service, repository, author_id, project_data
    ):
        repository.get_category.return_value = None

        with pytest.raises(CategoryNotFoundError):
            service.create_project(author_id, project_data)

    def test_does_not_create_tags_or_persist_when_category_missing(
        self, service, repository, author_id, project_data
    ):
        repository.get_category.return_value = None

        with pytest.raises(CategoryNotFoundError):
            service.create_project(author_id, project_data)

        repository.get_or_create_tags.assert_not_called()
        repository.add.assert_not_called()

    def test_handles_empty_tags(self, service, repository, author_id, project_data):
        project_data.tags = []
        repository.get_category.return_value = MagicMock()
        repository.get_or_create_tags.return_value = []

        project = service.create_project(author_id, project_data)

        repository.get_or_create_tags.assert_called_once_with([])
        assert project.tags == []


class TestUpdateProject:
    @pytest.fixture
    def project(self, author_id):
        return Project(
            author_id=author_id,
            title="Original title",
            summary="Original summary",
            description="Original description",
            category_id=uuid.uuid4(),
        )

    def test_updates_owned_project_fields(
        self, service, repository, project, author_id
    ):
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value
        data = ProjectUpdate(
            title="Updated title",
            summary="Updated summary",
            description="Updated description",
        )

        result = service.update_project(project.id, author_id, data)

        assert result is project
        assert project.title == "Updated title"
        assert project.summary == "Updated summary"
        assert project.description == "Updated description"
        repository.update.assert_called_once_with(project)

    def test_rejects_missing_project(self, service, repository, author_id):
        project_id = uuid.uuid4()
        repository.get.return_value = None

        with pytest.raises(Exception, match="does not exist"):
            service.update_project(project_id, author_id, ProjectUpdate(title="New"))

        repository.update.assert_not_called()


    def test_rejects_project_owned_by_another_user(
        self, service, repository, project
    ):
        repository.get.return_value = project

        with pytest.raises(Exception, match="does not own"):
            service.update_project(project.id, uuid.uuid4(), ProjectUpdate(title="New"))

        repository.update.assert_not_called()

    def test_validates_replacement_category(
        self, service, repository, project, author_id
    ):
        repository.get.return_value = project
        repository.get_category.return_value = None
        category_id = uuid.uuid4()

        with pytest.raises(CategoryNotFoundError):
            service.update_project(
                project.id, author_id, ProjectUpdate(category_id=category_id)
            )

        repository.update.assert_not_called()


class TestSaveDraft:
    @pytest.fixture
    def project(self, author_id):
        return Project(
            author_id=author_id,
            title="Draft title",
            summary="Draft summary",
            description="Draft description",
            category_id=uuid.uuid4(),
        )

    def test_saves_owned_private_draft_without_publishing(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.DRAFT
        project.public = False
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value
        data = ProjectUpdate(
            title="Updated draft title",
            description="Updated draft description",
        )

        result = service.save_draft(project.id, author_id, data)

        assert result is project
        assert project.title == "Updated draft title"
        assert project.description == "Updated draft description"
        assert project.status == ProjectStatus.DRAFT
        assert project.public is False
        repository.update.assert_called_once_with(project)

    def test_rejects_saving_published_project_as_draft(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.ACTIVE
        project.public = True
        repository.get.return_value = project

        with pytest.raises(
            InvalidProjectStatusTransitionError,
            match="private draft",
        ):
            service.save_draft(project.id, author_id, ProjectUpdate(title="New"))

        repository.update.assert_not_called()

    def test_rejects_saving_draft_owned_by_another_user(
        self, service, repository, project
    ):
        repository.get.return_value = project

        with pytest.raises(Exception, match="does not own"):
            service.save_draft(project.id, uuid.uuid4(), ProjectUpdate(title="New"))

        repository.update.assert_not_called()


class TestAutosaveProject:
    @pytest.fixture
    def project(self, author_id):
        return Project(
            author_id=author_id,
            title="Draft title",
            summary="Draft summary",
            description="Draft description",
            category_id=uuid.uuid4(),
        )

    def test_autosaves_private_draft_and_sets_timestamp(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.DRAFT
        project.public = False
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value

        result = service.autosave_project(
            project.id,
            author_id,
            ProjectUpdate(title="Autosaved title"),
        )

        assert result is project
        assert project.title == "Autosaved title"
        assert project.status == ProjectStatus.DRAFT
        assert project.public is False
        assert project.last_autosaved_at is not None
        assert project.last_autosaved_at.tzinfo is not None
        repository.update.assert_called_once_with(project)

    def test_rejects_autosaving_published_project(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.ACTIVE
        project.public = True
        repository.get.return_value = project

        with pytest.raises(
            InvalidProjectStatusTransitionError,
            match="private draft",
        ):
            service.autosave_project(
                project.id,
                author_id,
                ProjectUpdate(title="Should fail"),
            )

        repository.update.assert_not_called()


class TestUpdateStatus:
    @pytest.fixture
    def project(self, author_id):
        return Project(
            author_id=author_id,
            title="Original title",
            summary="Original summary",
            description="Original description",
            category_id=uuid.uuid4(),
        )

    def test_sets_active_status_and_clears_completed_at(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.COMPLETED
        project.completed_at = datetime.now(timezone.utc)
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value
        project.public = True

        result = service.update_status(
            project.id,
            author_id,
            ProjectStatusUpdate(status=ProjectStatus.ACTIVE),
        )

        assert result is project
        assert project.status == ProjectStatus.ACTIVE
        assert project.completed_at is None
        repository.update.assert_called_once_with(project)

    def test_sets_completed_status_and_timestamp(
        self, service, repository, project, author_id
    ):
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value
        project.public = True

        result = service.update_status(
            project.id,
            author_id,
            ProjectStatusUpdate(status=ProjectStatus.COMPLETED),
        )

        assert result is project
        assert project.status == ProjectStatus.COMPLETED
        assert project.completed_at is not None
        repository.update.assert_called_once_with(project)

    def test_rejects_status_reset_to_draft(self):
        with pytest.raises(ValueError, match="ACTIVE or COMPLETED"):
            ProjectStatusUpdate(status=ProjectStatus.DRAFT)

    def test_rejects_status_change_for_another_user(
        self, service, repository, project
    ):
        repository.get.return_value = project

        with pytest.raises(Exception, match="does not own"):
            service.update_status(
                project.id,
                uuid.uuid4(),
                ProjectStatusUpdate(status=ProjectStatus.ACTIVE),
            )

        repository.update.assert_not_called()

    def test_rejects_status_change_before_publishing(
        self, service, repository, project, author_id
    ):
        repository.get.return_value = project

        with pytest.raises(InvalidProjectStatusTransitionError, match="published"):
            service.update_status(
                project.id,
                author_id,
                ProjectStatusUpdate(status=ProjectStatus.COMPLETED),
            )

        repository.update.assert_not_called()


    def test_rejects_status_change_on_archived_project(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.ARCHIVED
        project.public = False
        repository.get.return_value = project

        with pytest.raises(InvalidProjectStatusTransitionError, match="restored"):
            service.update_status(
                project.id,
                author_id,
                ProjectStatusUpdate(status=ProjectStatus.ACTIVE),
            )

        repository.update.assert_not_called()

    def test_rejects_archiving_through_status_endpoint(self):
        with pytest.raises(ValueError, match="ACTIVE or COMPLETED"):
            ProjectStatusUpdate(status=ProjectStatus.ARCHIVED)


class TestPublishProject:
    @pytest.fixture
    def project(self, author_id):
        return Project(
            author_id=author_id,
            title="Draft project",
            summary="A draft summary",
            description="A draft description",
            category_id=uuid.uuid4(),
        )

    def test_publishes_draft_as_active_and_public(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.DRAFT
        project.public = False
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value

        result = service.publish_project(project.id, author_id)

        assert result is project
        assert project.status == ProjectStatus.ACTIVE
        assert project.public is True
        assert project.published_at is not None
        assert project.completed_at is None
        repository.update.assert_called_once_with(project)

    def test_rejects_publishing_an_already_published_project(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.ACTIVE
        project.public = True
        repository.get.return_value = project

        with pytest.raises(InvalidProjectStatusTransitionError, match="already published"):
            service.publish_project(project.id, author_id)

        repository.update.assert_not_called()


class TestArchiveProject:
    @pytest.fixture
    def project(self, author_id):
        return Project(
            author_id=author_id,
            title="Published project",
            summary="A published summary",
            description="A published description",
            category_id=uuid.uuid4(),
        )

    @pytest.mark.parametrize(
        "status", [ProjectStatus.ACTIVE, ProjectStatus.COMPLETED]
    )
    def test_archives_published_project_and_keeps_its_history(
        self, service, repository, project, author_id, status
    ):
        published_at = datetime.now(timezone.utc)
        completed_at = published_at if status == ProjectStatus.COMPLETED else None
        project.status = status
        project.public = True
        project.published_at = published_at
        project.completed_at = completed_at
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value

        result = service.archive_project(project.id, author_id)

        assert result is project
        assert project.status == ProjectStatus.ARCHIVED
        assert project.public is False
        assert project.archived_at is not None
        assert project.published_at == published_at
        assert project.completed_at == completed_at
        repository.update.assert_called_once_with(project)

    @pytest.mark.parametrize(
        "status", [ProjectStatus.DRAFT, ProjectStatus.ARCHIVED]
    )
    def test_rejects_archiving_unpublished_project(
        self, service, repository, project, author_id, status
    ):
        project.status = status
        project.public = False
        repository.get.return_value = project

        with pytest.raises(InvalidProjectStatusTransitionError, match="archived"):
            service.archive_project(project.id, author_id)

        repository.update.assert_not_called()

    def test_rejects_archiving_another_users_project(
        self, service, repository, project
    ):
        project.status = ProjectStatus.ACTIVE
        project.public = True
        repository.get.return_value = project

        with pytest.raises(ProjectNotOwnedError):
            service.archive_project(project.id, uuid.uuid4())

        repository.update.assert_not_called()

    def test_rejects_missing_project(self, service, repository, author_id):
        repository.get.return_value = None

        with pytest.raises(ProjectNotFoundError):
            service.archive_project(uuid.uuid4(), author_id)


class TestRestoreProject:
    @pytest.fixture
    def project(self, author_id):
        return Project(
            author_id=author_id,
            title="Archived project",
            summary="An archived summary",
            description="An archived description",
            category_id=uuid.uuid4(),
            status=ProjectStatus.ARCHIVED,
            public=False,
            published_at=datetime.now(timezone.utc),
            archived_at=datetime.now(timezone.utc),
        )

    def test_restores_active_project_as_public(
        self, service, repository, project, author_id
    ):
        published_at = project.published_at
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value

        result = service.restore_project(project.id, author_id)

        assert result is project
        assert project.status == ProjectStatus.ACTIVE
        assert project.public is True
        assert project.archived_at is None
        assert project.published_at == published_at
        repository.update.assert_called_once_with(project)

    def test_restores_completed_project_as_completed(
        self, service, repository, project, author_id
    ):
        completed_at = datetime.now(timezone.utc)
        project.completed_at = completed_at
        repository.get.return_value = project
        repository.update.side_effect = lambda value: value

        service.restore_project(project.id, author_id)

        assert project.status == ProjectStatus.COMPLETED
        assert project.completed_at == completed_at
        assert project.public is True

    @pytest.mark.parametrize(
        "status",
        [ProjectStatus.DRAFT, ProjectStatus.ACTIVE, ProjectStatus.COMPLETED],
    )
    def test_rejects_restoring_project_that_is_not_archived(
        self, service, repository, project, author_id, status
    ):
        project.status = status
        repository.get.return_value = project

        with pytest.raises(InvalidProjectStatusTransitionError, match="restored"):
            service.restore_project(project.id, author_id)

        repository.update.assert_not_called()

    def test_rejects_restoring_another_users_project(
        self, service, repository, project
    ):
        repository.get.return_value = project

        with pytest.raises(ProjectNotOwnedError):
            service.restore_project(project.id, uuid.uuid4())

        repository.update.assert_not_called()


class TestAcceptsInteractions:
    @pytest.mark.parametrize(
        ("status", "public", "expected"),
        [
            (ProjectStatus.DRAFT, False, False),
            (ProjectStatus.ACTIVE, True, True),
            (ProjectStatus.COMPLETED, True, True),
            (ProjectStatus.ARCHIVED, False, False),
        ],
    )
    def test_only_published_public_projects_accept_interactions(
        self, status, public, expected
    ):
        project = Project(status=status, public=public)

        assert project.accepts_interactions is expected


class TestDeleteProject:
    def test_deletes_owned_project(self, service, repository, author_id):
        project = MagicMock(spec=Project, author_id=author_id)
        project.banner_file_asset_id = None
        repository.get.return_value = project
        project_id = uuid.uuid4()

        service.delete_project(project_id, author_id)

        repository.get.assert_called_once_with(project_id)
        repository.delete.assert_called_once_with(project)

    def test_raises_when_project_not_found(self, service, repository, author_id):
        repository.get.return_value = None
        project_id = uuid.uuid4()

        with pytest.raises(ProjectNotFoundError):
            service.delete_project(project_id, author_id)

        repository.delete.assert_not_called()

    def test_rejects_deleting_another_users_project(
        self, service, repository, author_id
    ):
        repository.get.return_value = MagicMock(spec=Project, author_id=uuid.uuid4())
        project_id = uuid.uuid4()

        with pytest.raises(ProjectNotOwnedError):
            service.delete_project(project_id, author_id)

        repository.delete.assert_not_called()
class TestGetProjectForView:
    @pytest.fixture
    def project(self, author_id):
        return Project(
            id=uuid.uuid4(),
            author_id=author_id,
            title="Viewable project",
            summary="A summary",
            description="A description",
            status=ProjectStatus.ACTIVE,
            public=True,
            category=Category(id=uuid.uuid4(), name="Crochet", description=""),
            tags=[],
            created_at=datetime.now(timezone.utc),
        )

    def test_public_project_is_visible_to_anonymous_viewers(
        self, service, repository, project
    ):
        repository.get_with_author.return_value = (project, "anna", None)

        result = service.get_project_for_view(project.id, None)

        assert result["id"] == project.id
        assert result["is_owner"] is False

    def test_private_draft_is_visible_to_its_owner(
        self, service, repository, project, author_id
    ):
        project.status = ProjectStatus.DRAFT
        project.public = False
        repository.get_with_author.return_value = (project, "anna", None)

        result = service.get_project_for_view(project.id, author_id)

        assert result["id"] == project.id
        assert result["is_owner"] is True

    def test_private_draft_is_hidden_from_other_users(
        self, service, repository, project
    ):
        project.status = ProjectStatus.DRAFT
        project.public = False
        repository.get_with_author.return_value = (project, "anna", None)

        with pytest.raises(ProjectNotFoundError):
            service.get_project_for_view(project.id, uuid.uuid4())

    def test_private_draft_is_hidden_from_anonymous_viewers(
        self, service, repository, project
    ):
        project.status = ProjectStatus.DRAFT
        project.public = False
        repository.get_with_author.return_value = (project, "anna", None)

        with pytest.raises(ProjectNotFoundError):
            service.get_project_for_view(project.id, None)

    def test_missing_project_raises_not_found(self, service, repository):
        repository.get_with_author.return_value = None

        with pytest.raises(ProjectNotFoundError):
            service.get_project_for_view(uuid.uuid4(), None)

    def test_includes_author_details(self, service, repository, project):
        repository.get_with_author.return_value = (
            project, "anna", "profile-pictures/anna.png"
        )

        result = service.get_project_for_view(project.id, None)

        assert result["author"] == {
            "username": "anna",
            "profile_picture_link": profile_picture_url("profile-pictures/anna.png"),
        }
