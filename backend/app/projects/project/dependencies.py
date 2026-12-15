# AI declaration: Below 50% AI-generated
import uuid

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.accounts.auth.exceptions import InvalidTokenError
from app.accounts.auth.repository import AuthRepository
from app.accounts.auth.service import AuthService
from app.accounts.users.dependencies import get_current_user
from app.accounts.users.models import User
from app.accounts.users.repository import UserRepository
from app.core.database import get_session
from app.media.dependencies import get_upload_service
from app.media.dependencies import get_object_storage
from app.media.service import ObjectStorage, UploadService
from app.projects.project.banner_service import ProjectBannerService
from app.projects.project.repository import ProjectRepository
from app.projects.project.service import ProjectService

optional_bearer = HTTPBearer(auto_error=False)


def get_current_user_id(user: User = Depends(get_current_user)) -> uuid.UUID:
    return user.id


def get_optional_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(optional_bearer),
    session: Session = Depends(get_session, scope="function"),
) -> uuid.UUID | None:
    if credentials is None:
        return None

    auth = AuthService(UserRepository(session), AuthRepository(session))
    try:
        return auth.get_user_from_access_token(credentials.credentials).id
    except (InvalidTokenError, ValueError):
        return None


def get_project_service(
    session: Session = Depends(get_session, scope="function"),
) -> ProjectService:
    return ProjectService(ProjectRepository(session))


def get_project_banner_service(
    session: Session = Depends(get_session, scope="function"),
    upload_service: UploadService = Depends(get_upload_service),
    storage: ObjectStorage = Depends(get_object_storage),
) -> ProjectBannerService:
    return ProjectBannerService(
        ProjectRepository(session),
        upload_service,
        storage,
    )
