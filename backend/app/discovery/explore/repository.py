# AI declaration: No substantial AI-generated code
"""Data access for explore and search."""

import uuid
from collections.abc import Sequence

from sqlalchemy import Text, cast, func, literal_column, or_, select
from sqlalchemy.dialects.postgresql import TSQUERY
from sqlalchemy.engine import RowMapping
from sqlalchemy.orm import Session

from app.projects.project.enums import PUBLISHED_STATUSES, ProjectStatus
from app.projects.project.models import Category, Project, Tag, project_tags

MAX_SEARCH_DESCRIPTION_LENGTH = 10_000


def find_project_matches(
    session: Session,
    keywords: str,
    viewer_id: uuid.UUID | None,
    *,
    limit: int,
    offset: int,
) -> tuple[Sequence[RowMapping], int]:
    # Drop English stop words before allowing any remaining keyword to match.
    all_terms = func.plainto_tsquery("english", keywords)
    any_term = cast(func.replace(cast(all_terms, Text), " & ", " | "), TSQUERY)
    phrase = func.phraseto_tsquery("simple", keywords)

    tags_by_project = (
        select(project_tags.c.project_id, func.string_agg(Tag.name, " ").label("names"))
        .select_from(project_tags.join(Tag, project_tags.c.tag_id == Tag.id))
        .group_by(project_tags.c.project_id)
        .subquery()
    )
    description_text = func.left(Project.description, MAX_SEARCH_DESCRIPTION_LENGTH)

    # Fixed SQL literals let PostgreSQL infer the "char" type for each weight.
    document = (
        func.setweight(func.to_tsvector("english", Project.title), literal_column("'A'"))
        .op("||")(
            func.setweight(
                func.to_tsvector("english", func.concat_ws(" ", description_text, Project.summary)),
                literal_column("'B'"),
            )
        )
        .op("||")(
            func.setweight(
                func.to_tsvector("english", func.coalesce(tags_by_project.c.names, "")),
                literal_column("'C'"),
            )
        )
    )
    exact_match = or_(
        func.to_tsvector("simple", Project.title).bool_op("@@")(phrase),
        func.to_tsvector("simple", description_text).bool_op("@@")(phrase),
    )
    visible = Project.public.is_(True) & Project.status.in_(PUBLISHED_STATUSES)
    if viewer_id is not None:
        visible = or_(visible, Project.author_id == viewer_id)

    statement = (
        select(
            Project.id,
            Project.title,
            Project.summary,
            Category.name.label("category"),
            Project.status,
        )
        .select_from(Project)
        .join(Category, Category.id == Project.category_id)
        .outerjoin(tags_by_project, tags_by_project.c.project_id == Project.id)
        .where(
            Project.status != ProjectStatus.ARCHIVED,
            visible,
            document.bool_op("@@")(any_term),
        )
        .order_by(
            exact_match.desc(),
            func.ts_rank(document, any_term).desc(),
            Project.created_at.desc(),
            Project.id,
        )
        .limit(limit)
        .offset(offset)
    )
    total = session.scalar(
        select(func.count()).select_from(
            statement.limit(None).offset(None).order_by(None).subquery()
        )
    ) or 0
    return session.execute(statement).mappings().all(), total
