# AI declaration: 50% or more AI-generated
import uuid
from collections.abc import Callable, Iterator
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

# Registers every model, so foreign keys resolve in create_all.
import app.core.models_registry  # noqa: F401  pylint: disable=unused-import
from app.accounts.users.models import User
from app.core.base import Base
from app.core.database import get_session
from app.media.enums import UploadKind, UploadStatus
from app.media.models import FileAsset
from app.media.kinds import UPLOAD_KINDS
from app.media.dependencies import get_object_storage
from app.projects.project.dependencies import (
    get_current_user_id,
    get_optional_current_user_id,
)
from app.projects.project.enums import ProjectStatus
from app.projects.project.models import Category, Project
from app.projects.resources.models import ProjectResource, ProjectResourceLink
from app.projects.resources.schemas import MAX_RESOURCE_DESCRIPTION_LENGTH
from app.projects.resources.router import router as resources_router

# --------------------------------------------------------------------------
# Fixtures
# --------------------------------------------------------------------------


@pytest.fixture
def engine() -> Iterator[Engine]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    event.listen(
        engine,
        "connect",
        lambda dbapi_connection, _: dbapi_connection.execute("PRAGMA foreign_keys=ON"),
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db(engine: Engine) -> Iterator[Session]:
    with Session(engine, expire_on_commit=False) as session:
        yield session


@pytest.fixture
def api(engine: Engine) -> Iterator[FastAPI]:
    app = FastAPI()
    app.include_router(resources_router, prefix="/projects")

    def override_get_session() -> Iterator[Session]:
        with Session(engine, expire_on_commit=False) as session:
            try:
                yield session
                session.commit()
            except Exception:
                session.rollback()
                raise

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_optional_current_user_id] = lambda: None
    yield app
    app.dependency_overrides.clear()


def authenticate_as(api: FastAPI, user: User) -> None:
    api.dependency_overrides[get_current_user_id] = lambda: user.id
    api.dependency_overrides[get_optional_current_user_id] = lambda: user.id


@pytest.fixture
def make_user(db: Session) -> Callable[[str], User]:
    def _make_user(username: str) -> User:
        user = User(id=uuid.uuid4(), username=username, email=f"{username}@example.com")
        db.add(user)
        db.commit()
        return user

    return _make_user


@pytest.fixture
def owner(make_user: Callable[[str], User]) -> User:
    return make_user("owner")


@pytest.fixture
def make_project(db: Session) -> Callable[..., Project]:
    def _make_project(author: User, *, public: bool = False) -> Project:
        category = Category(name=f"category-{uuid.uuid4().hex[:8]}", description="")
        db.add(category)
        db.flush()
        project = Project(
            author_id=author.id,
            title="Project",
            body="",
            public=public,
            summary="A project",
            category=category,
            status=ProjectStatus.ACTIVE if public else ProjectStatus.DRAFT,
        )
        db.add(project)
        db.commit()
        return project

    return _make_project


@pytest.fixture
def project(make_project: Callable[..., Project], owner: User) -> Project:
    return make_project(owner)


@pytest.fixture
def make_asset(db: Session) -> Callable[..., FileAsset]:
    def _make_asset(
        owner: User,
        *,
        kind: UploadKind = UploadKind.RESOURCE,
        status: UploadStatus = UploadStatus.READY,
        attached: bool = False,
        filename: str = "Bracket.STL",
    ) -> FileAsset:
        asset = FileAsset(
            owner_id=owner.id,
            kind=kind,
            filename=filename,
            mime_type="application/octet-stream",
            size_bytes=2048,
            storage_key=f"resources/{owner.id}/{uuid.uuid4()}",
            status=status,
            attached=attached,
        )
        db.add(asset)
        db.commit()
        return asset

    return _make_asset


@pytest.fixture
def client(api: FastAPI, owner: User) -> Iterator[TestClient]:
    authenticate_as(api, owner)
    with TestClient(api) as test_client:
        yield test_client


def attach(
    client: TestClient, project_id: uuid.UUID, upload_id: uuid.UUID, **extra: Any
):
    return client.post(
        f"/projects/{project_id}/resources",
        json={"upload_id": str(upload_id), **extra},
    )


def create_link(
    client: TestClient,
    project_id: uuid.UUID,
    *,
    title: str = "Reference",
    url: str = "https://example.com/guide",
):
    return client.post(
        f"/projects/{project_id}/resources/links",
        json={"title": title, "url": url},
    )


# --------------------------------------------------------------------------
# POST /projects/{project_id}/resources
# --------------------------------------------------------------------------


def test_owner_attaches_a_ready_upload(
    client: TestClient, db: Session, project: Project, owner: User, make_asset
):
    asset = make_asset(owner)

    response = attach(client, project.id, asset.id)

    assert response.status_code == 201
    body = response.json()
    assert body["project_id"] == str(project.id)
    assert body["title"] == "Bracket.STL"
    assert body["filename"] == "Bracket.STL"
    assert body["mime_type"] == "application/octet-stream"
    assert body["size"] == 2048
    db.refresh(asset)
    assert asset.attached is True


def test_title_is_used_when_given(
    client: TestClient, project: Project, owner: User, make_asset
):
    response = attach(
        client, project.id, make_asset(owner).id, title="  Mounting bracket  "
    )

    assert response.json()["title"] == "Mounting bracket"


def test_non_owner_is_forbidden(api: FastAPI, project: Project, make_user, make_asset):
    intruder = make_user("intruder")
    authenticate_as(api, intruder)
    with TestClient(api) as intruder_client:
        response = attach(intruder_client, project.id, make_asset(intruder).id)

    assert response.status_code == 403


def test_unknown_project_is_not_found(client: TestClient, owner: User, make_asset):
    assert attach(client, uuid.uuid4(), make_asset(owner).id).status_code == 404


@pytest.mark.parametrize(
    "asset_options",
    [
        {"status": UploadStatus.PENDING},
        {"status": UploadStatus.FAILED},
        # Still being made into its WebP versions.
        {"status": UploadStatus.PROCESSING},
        {"kind": UploadKind.PICTURE},
        # Uploaded for an update, not for the project's files.
        {"kind": UploadKind.UPDATE_MEDIA},
        {"attached": True},
    ],
)
def test_unavailable_upload_is_a_conflict(
    client: TestClient, project: Project, owner: User, make_asset, asset_options
):
    response = attach(client, project.id, make_asset(owner, **asset_options).id)

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This file can't be added to the project. Try uploading it again."
    )


def test_another_users_upload_is_a_conflict(
    client: TestClient, project: Project, make_user, make_asset
):
    someone_else = make_user("someone")
    assert attach(client, project.id, make_asset(someone_else).id).status_code == 409


def test_unknown_upload_is_a_conflict(client: TestClient, project: Project):
    assert attach(client, project.id, uuid.uuid4()).status_code == 409


def test_an_upload_can_only_be_attached_once(
    client: TestClient, project: Project, owner: User, make_asset, make_project
):
    asset = make_asset(owner)
    assert attach(client, project.id, asset.id).status_code == 201

    other_project = make_project(owner)
    assert attach(client, other_project.id, asset.id).status_code == 409


# --------------------------------------------------------------------------
# Resource descriptions on upload
# --------------------------------------------------------------------------


def test_description_is_saved_with_the_upload(
    client: TestClient, db: Session, project: Project, owner: User, make_asset
):
    response = attach(
        client,
        project.id,
        make_asset(owner).id,
        description="  Holds the motor to the frame.\nPrint at 20% infill.  ",
    )

    assert response.status_code == 201
    body = response.json()
    assert body["description"] == (
        "Holds the motor to the frame.\nPrint at 20% infill."
    )
    stored = db.get(ProjectResource, uuid.UUID(body["id"]))
    assert stored is not None
    assert stored.description == body["description"]


@pytest.mark.parametrize("extra", [{}, {"description": None}, {"description": "   "}])
def test_description_is_optional(
    client: TestClient, project: Project, owner: User, make_asset, extra
):
    response = attach(client, project.id, make_asset(owner).id, **extra)

    assert response.status_code == 201
    assert response.json()["description"] == ""


def test_description_at_the_limit_is_accepted(
    client: TestClient, project: Project, owner: User, make_asset
):
    description = "a" * MAX_RESOURCE_DESCRIPTION_LENGTH

    response = attach(client, project.id, make_asset(owner).id, description=description)

    assert response.status_code == 201
    assert response.json()["description"] == description


def test_newlines_and_tabs_are_allowed(
    client: TestClient, project: Project, owner: User, make_asset
):
    description = "Step 1:\tsand\r\nStep 2:\tprime"

    response = attach(client, project.id, make_asset(owner).id, description=description)

    assert response.status_code == 201
    assert response.json()["description"] == description


def test_surrounding_whitespace_does_not_count_toward_the_limit(
    client: TestClient, project: Project, owner: User, make_asset
):
    description = "  " + "a" * MAX_RESOURCE_DESCRIPTION_LENGTH + "  "

    response = attach(client, project.id, make_asset(owner).id, description=description)

    assert response.status_code == 201


@pytest.mark.parametrize(
    "description",
    [
        "a" * (MAX_RESOURCE_DESCRIPTION_LENGTH + 1),
        "Null\x00byte",
        "Bell\x07character",
        "Delete\x7fcharacter",
        # C1 controls, e.g. pasted from legacy text.
        "Next\x85line",
        "Application\x9fcommand",
        # Rejected at the edges too, rather than silently trimmed.
        "\x85Leading control",
        "Trailing control\x1f",
        123,
    ],
)
def test_invalid_description_is_rejected_on_upload(
    client: TestClient, db: Session, project: Project, make_asset, description
):
    asset = make_asset(db.get(User, project.author_id))

    response = attach(client, project.id, asset.id, description=description)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "description"]
    db.refresh(asset)
    assert asset.attached is False
    assert db.query(ProjectResource).count() == 0


# --------------------------------------------------------------------------
# PATCH /projects/{project_id}/resources/{resource_id}
# --------------------------------------------------------------------------


def edit(
    client: TestClient, project_id: uuid.UUID, resource_id: uuid.UUID, **body: Any
):
    return client.patch(f"/projects/{project_id}/resources/{resource_id}", json=body)


@pytest.fixture
def resource_id(client: TestClient, project: Project, owner: User, make_asset) -> uuid.UUID:
    response = attach(
        client, project.id, make_asset(owner).id, title="Bracket", description="Old"
    )
    return uuid.UUID(response.json()["id"])


def test_owner_edits_a_description(
    client: TestClient, db: Session, project: Project, resource_id: uuid.UUID
):
    response = edit(client, project.id, resource_id, description="  New text  ")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(resource_id)
    assert body["description"] == "New text"
    assert body["title"] == "Bracket"
    stored = db.get(ProjectResource, resource_id)
    assert stored is not None
    db.refresh(stored)
    assert stored.description == "New text"


def test_edited_description_is_listed_with_its_resource(
    client: TestClient, project: Project, owner: User, make_asset, resource_id
):
    other = attach(client, project.id, make_asset(owner).id, description="Other")
    edit(client, project.id, resource_id, description="Updated")

    listed = {
        item["id"]: item["description"]
        for item in client.get(f"/projects/{project.id}/resources").json()
    }

    assert listed == {str(resource_id): "Updated", other.json()["id"]: "Other"}


@pytest.mark.parametrize("cleared", ["", "   ", None])
def test_owner_clears_a_description(
    client: TestClient, project: Project, resource_id: uuid.UUID, cleared
):
    response = edit(client, project.id, resource_id, description=cleared)

    assert response.status_code == 200
    assert response.json()["description"] == ""


def test_empty_edit_keeps_the_description(
    client: TestClient, project: Project, resource_id: uuid.UUID
):
    response = edit(client, project.id, resource_id)

    assert response.status_code == 200
    assert response.json()["description"] == "Old"


@pytest.mark.parametrize(
    "body",
    [
        {"description": "a" * (MAX_RESOURCE_DESCRIPTION_LENGTH + 1)},
        {"description": "Null\x00byte"},
        {"description": "Next\x85line"},
        {"description": ["not", "text"]},
        # Unknown fields are refused rather than silently ignored.
        {"filename": "renamed.stl"},
    ],
)
def test_invalid_edit_is_rejected(
    client: TestClient, db: Session, project: Project, resource_id: uuid.UUID, body
):
    response = edit(client, project.id, resource_id, **body)

    assert response.status_code == 422
    stored = db.get(ProjectResource, resource_id)
    assert stored is not None
    db.refresh(stored)
    assert stored.description == "Old"


def test_non_owner_cannot_edit_a_description(
    api: FastAPI, db: Session, project: Project, resource_id: uuid.UUID, make_user
):
    authenticate_as(api, make_user("intruder"))
    with TestClient(api) as intruder:
        response = edit(intruder, project.id, resource_id, description="Hijacked")

    assert response.status_code == 403
    assert response.json()["detail"] == "You do not own this project"
    stored = db.get(ProjectResource, resource_id)
    assert stored is not None
    db.refresh(stored)
    assert stored.description == "Old"


def test_resource_cannot_be_edited_through_another_project(
    client: TestClient,
    db: Session,
    owner: User,
    make_project,
    resource_id: uuid.UUID,
):
    # Even the owner can't reach a resource through a project it isn't on.
    other_project = make_project(owner)

    response = edit(client, other_project.id, resource_id, description="Moved")

    assert response.status_code == 404
    assert response.json()["detail"] == "Resource not found"
    stored = db.get(ProjectResource, resource_id)
    assert stored is not None
    db.refresh(stored)
    assert stored.description == "Old"


def test_unknown_resource_is_not_found(client: TestClient, project: Project):
    response = edit(client, project.id, uuid.uuid4(), description="Anything")

    assert response.status_code == 404
    assert response.json()["detail"] == "Resource not found"


def test_editing_on_an_unknown_project_is_not_found(
    client: TestClient, resource_id: uuid.UUID
):
    response = edit(client, uuid.uuid4(), resource_id, description="Anything")

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


# --------------------------------------------------------------------------
# GET /projects/{project_id}/resources
# --------------------------------------------------------------------------


def test_owner_lists_resources_newest_first(
    client: TestClient, project: Project, owner: User, make_asset
):
    attach(client, project.id, make_asset(owner, filename="first.pdf").id)
    attach(client, project.id, make_asset(owner, filename="second.pdf").id)

    response = client.get(f"/projects/{project.id}/resources")

    assert response.status_code == 200
    assert [item["filename"] for item in response.json()] == ["second.pdf", "first.pdf"]


def test_anyone_can_list_a_public_projects_resources(
    api: FastAPI, make_project, owner: User
):
    public_project = make_project(owner, public=True)
    with TestClient(api) as anonymous:
        response = anonymous.get(f"/projects/{public_project.id}/resources")

    assert response.status_code == 200
    assert response.json() == []


def test_private_project_is_hidden_from_others(
    api: FastAPI, project: Project, make_user
):
    with TestClient(api) as anonymous:
        assert anonymous.get(f"/projects/{project.id}/resources").status_code == 404

    authenticate_as(api, make_user("intruder"))
    with TestClient(api) as intruder:
        assert intruder.get(f"/projects/{project.id}/resources").status_code == 404

@pytest.fixture
def attached_resource_id(
    client: TestClient, project: Project, owner: User, make_asset
) -> str:
    return attach(client, project.id, make_asset(owner).id).json()["id"]


def test_owner_downloads_the_original_file_with_its_name_and_type(
    client: TestClient, db: Session, project: Project, owner: User, make_asset
):
    asset = make_asset(owner, filename="Guide été.pdf")
    asset.mime_type = "application/pdf"
    db.commit()
    resource = attach(client, project.id, asset.id, title="Assembly guide").json()

    response = client.get(f"/projects/{project.id}/resources/{resource['id']}/download")

    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    url = urlparse(response.json()["download_url"])
    assert url.path.endswith(f"/{asset.storage_key}")
    query = parse_qs(url.query)
    assert query["response-content-disposition"] == [
        "attachment; filename*=UTF-8''Guide%20%C3%A9t%C3%A9.pdf"
    ]
    assert query["response-content-type"] == ["application/pdf"]


def test_anonymous_viewer_can_download_a_public_projects_resource(
    api: FastAPI, client: TestClient, make_project, owner: User, make_asset
):
    project = make_project(owner, public=True)
    resource = attach(client, project.id, make_asset(owner).id).json()
    api.dependency_overrides[get_optional_current_user_id] = lambda: None

    response = client.get(f"/projects/{project.id}/resources/{resource['id']}/download")

    assert response.status_code == 200
    assert response.json()["download_url"]


def test_private_project_resources_are_hidden_from_other_viewers(
    api: FastAPI, client: TestClient, project: Project, attached_resource_id: str, make_user
):
    path = f"/projects/{project.id}/resources/{attached_resource_id}/download"
    api.dependency_overrides[get_optional_current_user_id] = lambda: None

    anonymous = client.get(path)
    assert anonymous.status_code == 404
    assert anonymous.json() == {"detail": "Project not found"}

    authenticate_as(api, make_user("other-viewer"))
    other_viewer = client.get(path)
    assert other_viewer.status_code == 404
    assert other_viewer.json() == {"detail": "Project not found"}


def test_resource_cannot_be_downloaded_through_another_project(
    client: TestClient, attached_resource_id: str, make_project, owner: User
):
    other_project = make_project(owner, public=True)

    response = client.get(
        f"/projects/{other_project.id}/resources/{attached_resource_id}/download"
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Resource not found"}


# --------------------------------------------------------------------------
# POST /projects/{project_id}/resources/links
# --------------------------------------------------------------------------


def test_owner_adds_an_external_link(client: TestClient, project: Project, db: Session):
    response = create_link(client, project.id, title="Setup guide")

    assert response.status_code == 201
    body = response.json()
    assert body["project_id"] == str(project.id)
    assert body["title"] == "Setup guide"
    assert body["url"] == "https://example.com/guide"
    assert body["id"]
    assert body["created_at"]
    assert db.query(ProjectResourceLink).count() == 1


def test_resource_link_title_is_trimmed(client: TestClient, project: Project):
    response = create_link(client, project.id, title="  Setup guide  ")

    assert response.status_code == 201
    assert response.json()["title"] == "Setup guide"


@pytest.mark.parametrize(
    ("title", "url"),
    [
        ("Guide", "javascript:alert(1)"),
        ("Guide", "ftp://example.com/file"),
        ("Guide", "not a URL"),
        ("   ", "https://example.com"),
    ],
)
def test_invalid_resource_link_is_rejected(
    client: TestClient, project: Project, title: str, url: str
):
    response = create_link(client, project.id, title=title, url=url)

    assert response.status_code == 422


def test_resource_link_url_limit_applies_after_normalization(
    client: TestClient, project: Project, db: Session
):
    url_at_limit = "https://example.com/" + "é" * 338

    accepted = create_link(client, project.id, url=url_at_limit)
    rejected = create_link(client, project.id, url=url_at_limit + "é")

    assert accepted.status_code == 201
    assert accepted.json()["url"] == "https://example.com/" + "%C3%A9" * 338
    assert len(accepted.json()["url"]) == 2048
    assert rejected.status_code == 422
    assert rejected.json()["detail"][0]["loc"] == ["body", "url"]
    assert db.query(ProjectResourceLink).count() == 1


def test_non_owner_cannot_add_a_resource_link(
    api: FastAPI, project: Project, make_user
):
    authenticate_as(api, make_user("intruder"))
    with TestClient(api) as intruder:
        response = create_link(intruder, project.id)

    assert response.status_code == 403
    assert response.json()["detail"] == "You do not own this project"


def test_unknown_project_cannot_receive_a_resource_link(
    client: TestClient,
):
    response = create_link(client, uuid.uuid4())

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


# --------------------------------------------------------------------------
# GET /projects/{project_id}/resources/links
# --------------------------------------------------------------------------


def test_owner_lists_resource_links_newest_first(client: TestClient, project: Project):
    create_link(client, project.id, title="First", url="https://example.com/first")
    create_link(client, project.id, title="Second", url="https://example.com/second")

    response = client.get(f"/projects/{project.id}/resources/links")

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Second", "First"]


def test_anonymous_users_can_list_public_project_links(
    api: FastAPI, make_project, owner: User
):
    public_project = make_project(owner, public=True)
    authenticate_as(api, owner)
    with TestClient(api) as owner_client:
        assert create_link(owner_client, public_project.id).status_code == 201

    api.dependency_overrides[get_optional_current_user_id] = lambda: None
    with TestClient(api) as anonymous:
        response = anonymous.get(f"/projects/{public_project.id}/resources/links")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_private_project_links_are_hidden_from_others(
    api: FastAPI, project: Project, make_user
):
    with TestClient(api) as anonymous:
        response = anonymous.get(f"/projects/{project.id}/resources/links")

    assert response.status_code == 404

    authenticate_as(api, make_user("link-intruder"))
    with TestClient(api) as intruder:
        response = intruder.get(f"/projects/{project.id}/resources/links")

    assert response.status_code == 404


def test_unknown_project_links_are_not_found(client: TestClient):
    response = client.get(f"/projects/{uuid.uuid4()}/resources/links")

    assert response.status_code == 404


# --------------------------------------------------------------------------
# DELETE /projects/{project_id}/resources/{resource_id}
# --------------------------------------------------------------------------


class _RecordingStorage:
    def __init__(self) -> None:
        self.deleted: list[tuple[str, str]] = []

    def delete_object(self, bucket: str, key: str) -> None:
        self.deleted.append((bucket, key))


@pytest.fixture
def recording_storage(api: FastAPI) -> _RecordingStorage:
    storage = _RecordingStorage()
    api.dependency_overrides[get_object_storage] = lambda: storage
    return storage


def test_owner_deletes_a_resource_and_schedules_r2_cleanup(
    recording_storage: _RecordingStorage,
    client: TestClient,
    db: Session,
    project: Project,
    make_asset,
):
    owner = db.get(User, project.author_id)
    assert owner is not None
    asset = make_asset(owner)
    created = attach(client, project.id, asset.id)
    assert created.status_code == 201
    resource_id = created.json()["id"]

    response = client.delete(f"/projects/{project.id}/resources/{resource_id}")

    assert response.status_code == 204
    assert response.content == b""
    assert db.query(ProjectResource).count() == 0
    assert db.query(FileAsset).count() == 0
    assert recording_storage.deleted == [
        (UPLOAD_KINDS[UploadKind.RESOURCE].bucket, asset.storage_key)
    ]
    assert client.get(f"/projects/{project.id}/resources").json() == []


def test_deleting_one_resource_keeps_sibling_resources(
    recording_storage: _RecordingStorage,
    client: TestClient,
    project: Project,
    owner: User,
    make_asset,
):
    first = attach(
        client, project.id, make_asset(owner, filename="first.stl").id
    ).json()
    second = attach(
        client, project.id, make_asset(owner, filename="second.stl").id
    ).json()

    response = client.delete(f"/projects/{project.id}/resources/{first['id']}")

    assert response.status_code == 204
    assert len(recording_storage.deleted) == 1
    remaining = client.get(f"/projects/{project.id}/resources").json()
    assert [item["id"] for item in remaining] == [second["id"]]


def test_non_owner_cannot_delete_a_resource(
    api: FastAPI,
    recording_storage: _RecordingStorage,
    client: TestClient,
    db: Session,
    project: Project,
):
    owner = db.get(User, project.author_id)
    assert owner is not None
    asset = FileAsset(
        owner_id=owner.id,
        kind=UploadKind.RESOURCE,
        filename="Bracket.STL",
        mime_type="application/octet-stream",
        size_bytes=2048,
        storage_key=f"resources/{owner.id}/{uuid.uuid4()}",
        status=UploadStatus.READY,
        attached=False,
    )
    db.add(asset)
    db.commit()
    created = attach(client, project.id, asset.id).json()

    intruder_user = User(
        id=uuid.uuid4(), username="intruder", email="intruder@example.com"
    )
    db.add(intruder_user)
    db.commit()
    authenticate_as(api, intruder_user)
    with TestClient(api) as intruder:
        response = intruder.delete(f"/projects/{project.id}/resources/{created['id']}")

    assert response.status_code == 403
    assert response.json()["detail"] == "You do not own this project"
    assert db.query(ProjectResource).count() == 1
    assert db.query(FileAsset).count() == 1
    assert not recording_storage.deleted


def test_delete_resource_rejects_unknown_project(client: TestClient):
    response = client.delete(f"/projects/{uuid.uuid4()}/resources/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


def test_delete_resource_rejects_unknown_resource(
    client: TestClient, project: Project
):
    response = client.delete(f"/projects/{project.id}/resources/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Resource not found"


def test_delete_resource_rejects_resource_from_another_project(
    recording_storage: _RecordingStorage,
    client: TestClient,
    db: Session,
    project: Project,
    make_project,
):
    owner = db.get(User, project.author_id)
    assert owner is not None
    other_project = make_project(owner)
    asset = FileAsset(
        owner_id=owner.id,
        kind=UploadKind.RESOURCE,
        filename="Bracket.STL",
        mime_type="application/octet-stream",
        size_bytes=2048,
        storage_key=f"resources/{owner.id}/{uuid.uuid4()}",
        status=UploadStatus.READY,
        attached=False,
    )
    db.add(asset)
    db.commit()
    created = attach(client, other_project.id, asset.id).json()

    response = client.delete(f"/projects/{project.id}/resources/{created['id']}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Resource not found"
    assert db.query(ProjectResource).count() == 1
    assert not recording_storage.deleted


# --------------------------------------------------------------------------
# DELETE /projects/{project_id}/resources/links/{link_id}
# --------------------------------------------------------------------------


def test_owner_deletes_a_resource_link(
    client: TestClient, db: Session, project: Project
):
    created = create_link(client, project.id, title="Tutorial").json()

    response = client.delete(
        f"/projects/{project.id}/resources/links/{created['id']}"
    )

    assert response.status_code == 204
    assert response.content == b""
    assert db.query(ProjectResourceLink).count() == 0
    assert client.get(f"/projects/{project.id}/resources/links").json() == []


def test_deleting_one_link_keeps_sibling_links(
    client: TestClient, project: Project
):
    first = create_link(client, project.id, title="First").json()
    second = create_link(client, project.id, title="Second").json()

    response = client.delete(
        f"/projects/{project.id}/resources/links/{first['id']}"
    )

    assert response.status_code == 204
    remaining = client.get(f"/projects/{project.id}/resources/links").json()
    assert [item["id"] for item in remaining] == [second["id"]]


def test_non_owner_cannot_delete_a_resource_link(
    api: FastAPI, client: TestClient, db: Session, project: Project, make_user
):
    created = create_link(client, project.id, title="Tutorial").json()

    authenticate_as(api, make_user("link-delete-intruder"))
    with TestClient(api) as intruder:
        response = intruder.delete(
            f"/projects/{project.id}/resources/links/{created['id']}"
        )

    assert response.status_code == 403
    assert response.json()["detail"] == "You do not own this project"
    assert db.query(ProjectResourceLink).count() == 1


def test_delete_resource_link_rejects_unknown_project(client: TestClient):
    response = client.delete(
        f"/projects/{uuid.uuid4()}/resources/links/{uuid.uuid4()}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


def test_delete_resource_link_rejects_unknown_link(
    client: TestClient, project: Project
):
    response = client.delete(
        f"/projects/{project.id}/resources/links/{uuid.uuid4()}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Resource link not found"


def test_delete_resource_link_rejects_link_from_another_project(
    client: TestClient, db: Session, project: Project, make_project, owner: User
):
    other_project = make_project(owner)
    created = create_link(client, other_project.id, title="Other link").json()

    response = client.delete(
        f"/projects/{project.id}/resources/links/{created['id']}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Resource link not found"
    assert db.query(ProjectResourceLink).count() == 1
