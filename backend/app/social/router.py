# AI declaration: Below 50% AI-generated
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.accounts.users.dependencies import get_current_user
from app.accounts.users.models import User
from app.accounts.users.repository import UserRepository
from app.accounts.users.schemas import PublicProfileResponse
from app.core.database import get_session
from app.media.service import profile_picture_url
from app.projects.project.dependencies import get_project_service
from app.projects.project.schemas import ProjectRead
from app.projects.project.service import ProjectService
from app.social.exceptions import (
    AlreadyFollowingError,
    FollowNotFoundError,
    SelfFollowError,
)
from app.social.repository import SocialRepository
from app.social.schemas import (
    CreatorFollowResponse,
    FollowingCreatorResponse,
    FollowingStatusResponse,
)
from app.social.service import SocialService

router = APIRouter(prefix="/follows", tags=["social"])
public_router = APIRouter(prefix="/users", tags=["users"])


def _followed_user(username: str, session: Session) -> User:
    if "/" in username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username cannot contain '/'",
        )
    user = UserRepository(session).get_user_by_username(username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


def _public_user(username: str, session: Session) -> User:
    if "/" in username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username cannot contain '/'",
        )
    user = UserRepository(session).get_user_by_username(username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


@public_router.get("/{username}", response_model=PublicProfileResponse)
def get_public_profile(
    username: str,
    session: Session = Depends(get_session, scope="function"),
) -> PublicProfileResponse:
    """Return a user's public profile with follow counts."""

    users = UserRepository(session)
    user = _public_user(username, session)
    return SocialService(SocialRepository(session)).get_public_profile(user, users)


@public_router.get(
    "/{username}/following",
    response_model=list[FollowingCreatorResponse],
)
def get_public_following(
    username: str,
    session: Session = Depends(get_session, scope="function"),
) -> list[FollowingCreatorResponse]:
    """Return the creators followed by a user."""

    user = _public_user(username, session)
    followed = SocialService(SocialRepository(session)).list_followed_creators(user)
    return [
        FollowingCreatorResponse(
            username=followed_user.username,
            bio=None if profile is None else profile.bio,
            profile_picture_link=profile_picture_url(
                None if profile is None else profile.profile_picture_key
            ),
            followed_at=follow.followed_at,
        )
        for followed_user, profile, follow in followed
    ]


@public_router.get("/{username}/projects", response_model=list[ProjectRead])
def list_public_projects(
    username: str,
    session: Session = Depends(get_session, scope="function"),
    service: ProjectService = Depends(get_project_service),
) -> list[ProjectRead]:
    """Return a creator's public, published projects, newest first."""

    user = _public_user(username, session)
    return service.list_published_by_author(user.id)


@router.get("/following", response_model=list[FollowingCreatorResponse])
def list_followed_creators(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session, scope="function"),
) -> list[FollowingCreatorResponse]:
    """Return the creators followed by the logged-in user."""

    followed = SocialService(SocialRepository(session)).list_followed_creators(
        current_user
    )
    return [
        FollowingCreatorResponse(
            username=user.username,
            bio=None if profile is None else profile.bio,
            profile_picture_link=profile_picture_url(
                None if profile is None else profile.profile_picture_key
            ),
            followed_at=follow.followed_at,
        )
        for user, profile, follow in followed
    ]


@router.get("/{username}", response_model=FollowingStatusResponse)
def get_following_status(
    username: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session, scope="function"),
) -> FollowingStatusResponse:
    """Return whether the logged-in user follows this creator."""

    followed = _followed_user(username, session)
    service = SocialService(SocialRepository(session))
    return FollowingStatusResponse(
        is_following=service.is_following(current_user, followed)
    )


@router.post(
    "/{username}",
    response_model=CreatorFollowResponse,
    status_code=status.HTTP_201_CREATED,
)
def follow_creator(
    username: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session, scope="function"),
) -> CreatorFollowResponse:
    """Follow a creator. Requires a logged-in user."""

    followed = _followed_user(username, session)
    service = SocialService(SocialRepository(session))
    try:
        return service.follow_creator(current_user, followed)
    except SelfFollowError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except AlreadyFollowingError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.delete("/{username}", status_code=status.HTTP_204_NO_CONTENT)
def unfollow_creator(
    username: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session, scope="function"),
) -> Response:
    """Unfollow a creator. Requires a logged-in user."""

    followed = _followed_user(username, session)
    service = SocialService(SocialRepository(session))
    try:
        service.unfollow_creator(current_user, followed)
    except FollowNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
