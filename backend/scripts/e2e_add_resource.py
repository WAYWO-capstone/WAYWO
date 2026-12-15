# AI declaration: 50% or more AI-generated
"""Adds a file resource to a project for the E2E tests.

E2E runs can't upload to R2, so this writes the verified file and the
resource straight to the database. Prints the new resource's id.

    python -m scripts.e2e_add_resource <project_id> <title>
"""

import sys
import uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.core.models_registry  # pylint: disable=unused-import  # loads every model
from app.core.config import settings
from app.media.enums import UploadKind, UploadStatus
from app.media.models import FileAsset
from app.projects.project.models import Project
from app.projects.resources.models import ProjectResource


def main() -> None:
    project_id, title = uuid.UUID(sys.argv[1]), sys.argv[2]

    with Session(create_engine(settings.database_url)) as session, session.begin():
        project = session.get(Project, project_id)
        if project is None:
            sys.exit(f"Project {project_id} not found.")

        asset = FileAsset(
            owner_id=project.author_id,
            kind=UploadKind.RESOURCE,
            filename=title,
            mime_type="application/pdf",
            size_bytes=2048,
            storage_key=f"e2e/{uuid.uuid4()}",
            status=UploadStatus.READY,
            attached=True,
        )
        resource = ProjectResource(project_id=project_id, file_asset=asset, title=title)
        session.add(resource)
        session.flush()
        print(resource.id)


if __name__ == "__main__":
    main()
