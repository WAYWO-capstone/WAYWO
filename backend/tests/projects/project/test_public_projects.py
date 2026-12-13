# AI declaration: 50% or more AI-generated
"""A creator's published projects are public, including to guests."""

from collections.abc import Iterator
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, get_session
from app.main import app
from app.projects.project.models import Category


@pytest.fixture
def session() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    def override_get_session() -> Iterator[Session]:
        yield session

    app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def category(session: Session) -> Category:
    category = Category(name=f"category-{uuid.uuid4().hex[:8]}", description="")
    session.add(category)
    session.flush()
    return category


def _register(client: TestClient) -> tuple[str, dict[str, str]]:
    suffix = uuid.uuid4().hex[:8]
    account = {
        "username": f"user-{suffix}",
        "email": f"user-{suffix}@example.com",
        "password": "password123",
    }
    client.post("/auth/register", json=account)
    response = client.post(
        "/auth/login",
        json={"login": account["email"], "password": account["password"]},
    )
    headers = {"Authorization": f"Bearer {response.json()['access_token']}"}
    return account["username"], headers


def _create_project(
    client: TestClient, headers: dict[str, str], category: Category, *, publish: bool
) -> str:
    response = client.post(
        "/projects",
        json={
            "title": "Crochet tote",
            "summary": "A sturdy bag",
            "description": "Lined, with reinforced handles.",
            "category_id": str(category.id),
        },
        headers=headers,
    )
    project_id = response.json()["id"]
    if publish:
        client.post(f"/projects/{project_id}/publish", headers=headers)
    return project_id


def test_guest_sees_published_projects_newest_first(
    client: TestClient, category: Category
) -> None:
    username, headers = _register(client)
    older = _create_project(client, headers, category, publish=True)
    newer = _create_project(client, headers, category, publish=True)
    client.patch(
        f"/projects/{older}/status", json={"status": "COMPLETED"}, headers=headers
    )
    draft = _create_project(client, headers, category, publish=False)

    response = client.get(f"/users/{username.upper()}/projects")

    assert response.status_code == 200
    projects = response.json()
    assert [project["id"] for project in projects] == [newer, older]
    assert draft not in [project["id"] for project in projects]
    assert [project["status"] for project in projects] == ["ACTIVE", "COMPLETED"]
    assert projects[0]["summary"] == "A sturdy bag"
    assert projects[0]["description"] == "Lined, with reinforced handles."
    assert projects[0]["category"]["name"] == category.name
    assert projects[0]["published_at"] >= projects[1]["published_at"]
    assert "email" not in projects[0]


def test_archived_and_other_creators_projects_are_left_out(
    client: TestClient, category: Category
) -> None:
    username, headers = _register(client)
    visible = _create_project(client, headers, category, publish=True)
    archived = _create_project(client, headers, category, publish=True)
    client.post(f"/projects/{archived}/archive", headers=headers)
    other_username, other_headers = _register(client)
    other_project = _create_project(client, other_headers, category, publish=True)

    response = client.get(f"/users/{username}/projects")

    assert response.status_code == 200
    ids = [project["id"] for project in response.json()]
    assert ids == [visible]
    assert archived not in ids
    assert other_project not in ids
    other_response = client.get(f"/users/{other_username}/projects")
    assert [project["id"] for project in other_response.json()] == [other_project]


def test_unknown_creator_has_no_project_list(client: TestClient) -> None:
    response = client.get("/users/missing-creator/projects")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}
