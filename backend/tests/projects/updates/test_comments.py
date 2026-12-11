# AI declaration: 50% or more AI-generated
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.accounts.auth.security import create_access_token
from app.core.config import settings
from app.feed_items.comments.models import COMMENT_BODY_MAX_LENGTH, Comment
from app.feed_items.comments.repository import CommentRepository
from app.feed_items.comments.router import router as comments_router
from app.feed_items.comments.service import CommentService
from app.media.service import profile_picture_url
from app.projects.project.enums import ProjectStatus
from app.projects.project.router import router as project_router
from app.projects.updates.models import Update


@pytest.fixture
def comments_client(api):
    api.include_router(comments_router)
    api.include_router(project_router, prefix="/projects")
    with TestClient(api) as client:
        yield client


@pytest.fixture
def commenter(make_user):
    return make_user("commenter")


@pytest.fixture
def make_update(db, project, owner):
    def create(*, public=True):
        update = Update(
            project_id=project.id,
            author_id=owner.id,
            title="Progress",
            body="A project update",
            public=public,
        )
        db.add(update)
        db.commit()
        return update

    return create


@pytest.fixture
def published_project(project):
    project.status = ProjectStatus.ACTIVE
    project.public = True
    return project


@pytest.fixture
def published_update(published_project, make_update):
    return make_update(public=published_project.public)


@pytest.fixture
def two_published_updates(published_update, make_update):
    return published_update, make_update()


def auth(user):
    token = create_access_token(str(user.id), settings.jwt_secret_key)
    return {"Authorization": f"Bearer {token}"}


def comments_url(update):
    return f"/updates/{update.id}/comments"


def post_comment(client, update, user, body="Great progress!"):
    return client.post(comments_url(update), json={"body": body}, headers=auth(user))


def add_reply(db, comment, author):
    reply = Comment(
        feed_item_id=comment.feed_item_id,
        parent_id=comment.id,
        author_id=author.id,
        body="A reply",
    )
    db.add(reply)
    db.commit()
    return reply


def stored_comment(db, response):
    assert response.status_code == 201
    return db.get(Comment, uuid.UUID(response.json()["id"]))


def test_post_comment_persists_feed_item_and_returns_update_context(
    comments_client, db, published_update, project, commenter
):
    response = post_comment(comments_client, published_update, commenter)
    comment = stored_comment(db, response)

    assert comment.feed_item_id == published_update.id
    assert response.json()["update_id"] == str(published_update.id)
    assert response.json()["project_id"] == str(project.id)
    assert comment.author_id == commenter.id
    assert comment.parent_id is None
    assert comment.body == response.json()["body"] == "Great progress!"
    assert response.json()["responses"] == []
    assert response.json()["is_mine"] is True


def test_guest_cannot_post_comment(comments_client, published_update):
    response = comments_client.post(comments_url(published_update), json={"body": "Hi"})
    assert response.status_code == 401


def test_draft_comments_are_visible_only_to_owner(
    comments_client, db, make_update, owner, commenter
):
    update = make_update(public=False)
    comment = Comment(
        feed_item_id=update.id, author_id=owner.id, body="Draft note"
    )
    db.add(comment)
    db.commit()
    url = comments_url(update)

    assert comments_client.get(url, headers=auth(owner)).json()[0]["id"] == str(comment.id)
    assert comments_client.get(url, headers=auth(commenter)).status_code == 404
    assert comments_client.get(url).status_code == 404
    assert post_comment(comments_client, update, commenter).status_code == 404
    assert post_comment(comments_client, update, owner).status_code == 403


def test_private_update_on_public_project_is_hidden(
    comments_client, published_project, make_update, owner, commenter
):
    private_update = make_update(public=False)
    url = comments_url(private_update)

    assert private_update.project_id == published_project.id
    assert comments_client.get(url).status_code == 404
    assert comments_client.get(url, headers=auth(commenter)).status_code == 404
    assert post_comment(comments_client, private_update, commenter).status_code == 404
    assert comments_client.get(url, headers=auth(owner)).json() == []


@pytest.mark.parametrize(
    ("body", "detail"),
    [
        ("", "Comment body cannot be blank"),
        (" \n\t", "Comment body cannot be blank"),
        (
            "a" * (COMMENT_BODY_MAX_LENGTH + 1),
            f"Comment body cannot exceed {COMMENT_BODY_MAX_LENGTH} characters",
        ),
        ("a\x00b", "Comment body cannot contain null characters"),
    ],
)
def test_invalid_comment_body(comments_client, published_update, commenter, body, detail):
    response = post_comment(comments_client, published_update, commenter, body)
    assert response.status_code == 400
    assert response.json() == {"detail": detail}


def test_missing_update(comments_client, commenter):
    url = f"/updates/{uuid.uuid4()}/comments"
    response = comments_client.post(url, json={"body": "Hi"}, headers=auth(commenter))
    assert response.status_code == 404
    assert comments_client.get(url).status_code == 404


def test_get_comments_orders_top_level_and_marks_ownership(
    comments_client, db, published_update, owner, commenter
):
    first = post_comment(comments_client, published_update, owner, "First")
    first_comment = stored_comment(db, first)
    second = post_comment(comments_client, published_update, commenter, "Second")
    stored_comment(db, second)
    add_reply(db, first_comment, commenter)

    response = comments_client.get(comments_url(published_update), headers=auth(commenter))
    assert response.status_code == 200
    comments = response.json()
    assert [item["id"] for item in comments] == [first.json()["id"], second.json()["id"]]
    assert [item["is_mine"] for item in comments] == [False, True]
    assert all(item["created_at"] for item in comments)
    assert all(item["responses"] == [] for item in comments)
    assert comments[0]["author"] == {
        "id": str(owner.id),
        "username": owner.username,
        "profile_picture_link": profile_picture_url(f"profile-pictures/{owner.username}.png"),
    }

    guest_response = comments_client.get(comments_url(published_update))
    assert guest_response.status_code == 200
    assert guest_response.json() == [dict(item, is_mine=False) for item in comments]


def test_deleting_update_cascades_to_comments_and_responses(
    comments_client, db, two_published_updates, owner, commenter
):
    published_update, other_update = two_published_updates
    comment = stored_comment(db, post_comment(comments_client, published_update, commenter))
    add_reply(db, comment, owner)
    other_comment = stored_comment(db, post_comment(comments_client, other_update, commenter))

    url = f"/projects/{published_update.project_id}/updates/{published_update.id}"
    assert comments_client.delete(url, headers=auth(owner)).status_code == 204
    assert list(db.scalars(select(Comment.id))) == [other_comment.id]


def test_deleting_project_cascades_to_comments_across_updates(
    comments_client, db, two_published_updates, owner, commenter
):
    for update in two_published_updates:
        comment = stored_comment(db, post_comment(comments_client, update, commenter))
        add_reply(db, comment, owner)

    project_url = f"/projects/{two_published_updates[0].project_id}"
    assert comments_client.delete(project_url, headers=auth(owner)).status_code == 204
    assert db.scalars(select(Comment.id)).first() is None


def test_deleting_parent_cascades_to_responses(
    comments_client, db, published_update, owner, commenter
):
    comment = stored_comment(db, post_comment(comments_client, published_update, commenter))
    add_reply(db, comment, owner)

    db.delete(comment)
    db.commit()
    assert db.scalars(select(Comment.id)).first() is None


def test_shared_comments_support_project_without_exposing_update_route(
    comments_client, db, published_project, commenter
):
    db.commit()
    service = CommentService(CommentRepository(db))
    comment, _, _ = service.create_comment(published_project.id, commenter.id, "Project note")
    db.commit()

    assert comment.feed_item_id == published_project.id
    assert [row[0].id for row in service.list_comments(published_project.id)] == [comment.id]
    assert comments_client.get(comments_url(published_project)).status_code == 404
    assert post_comment(comments_client, published_project, commenter).status_code == 404
