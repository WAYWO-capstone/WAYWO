# AI declaration: Below 50% AI-generated
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.projects.resources.models import ProjectResource, ProjectResourceLink


class ResourceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, resource: ProjectResource) -> ProjectResource:
        self._session.add(resource)
        self._session.flush()
        return resource

    def flush(self) -> None:
        self._session.flush()

    def get_for_project(
        self, project_id: uuid.UUID, resource_id: uuid.UUID
    ) -> ProjectResource | None:
        """The resource, only if it belongs to the given project."""
        return self._session.scalars(
            select(ProjectResource).where(
                ProjectResource.id == resource_id,
                ProjectResource.project_id == project_id,
            )
        ).one_or_none()

    def list_for_project(self, project_id: uuid.UUID) -> list[ProjectResource]:
        """A project's resources, newest first."""
        return list(
            self._session.scalars(
                select(ProjectResource)
                .where(ProjectResource.project_id == project_id)
                # id is a tie-breaker so the order stays stable for equal timestamps
                .order_by(ProjectResource.created_at.desc(), ProjectResource.id.desc())
            ).all()
        )


class ResourceLinkRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, link: ProjectResourceLink) -> ProjectResourceLink:
        self._session.add(link)
        self._session.flush()
        return link

    def get_for_project(
        self, project_id: uuid.UUID, link_id: uuid.UUID
    ) -> ProjectResourceLink | None:
        """The link, only if it belongs to the given project."""
        return self._session.scalars(
            select(ProjectResourceLink).where(
                ProjectResourceLink.id == link_id,
                ProjectResourceLink.project_id == project_id,
            )
        ).one_or_none()

    def delete(self, link: ProjectResourceLink) -> None:
        self._session.delete(link)
        self._session.flush()

    def list_for_project(self, project_id: uuid.UUID) -> list[ProjectResourceLink]:
        return list(
            self._session.scalars(
                select(ProjectResourceLink)
                .where(ProjectResourceLink.project_id == project_id)
                .order_by(
                    ProjectResourceLink.created_at.desc(),
                    ProjectResourceLink.id.desc(),
                )
            ).all()
        )
