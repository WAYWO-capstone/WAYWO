# AI declaration: No substantial AI-generated code
"""Data access for explore and search."""

import uuid
from collections.abc import Sequence

from sqlalchemy import Text, cast, func, literal_column, or_, select
from sqlalchemy.dialects.postgresql import TSQUERY
from sqlalchemy.engine import RowMapping
from sqlalchemy.orm import Session

from app.projects.project.enums import PUBLISHED_STATUSES
from app.projects.project.models import Category, Project, Tag, project_tags


def find_project_matches(
    session: Session, keywords: str, viewer_id: uuid.UUID | None
) -> Sequence[RowMapping]:
    # Parse the keywords, then let any individual word match.
    all_terms = func.plainto_tsquery("simple", keywords)
    any_term = cast(func.replace(cast(all_terms, Text), " & ", " | "), TSQUERY)
    phrase = func.phraseto_tsquery("simple", keywords)

    tags_by_project = (
        select(project_tags.c.project_id, func.string_agg(Tag.name, " ").label("names"))
        .select_from(project_tags.join(Tag, project_tags.c.tag_id == Tag.id))
        .group_by(project_tags.c.project_id)
        .subquery()
    )
    title = func.to_tsvector("simple", Project.title)
    description = func.to_tsvector("simple", Project.description)
    tags = func.to_tsvector("simple", func.coalesce(tags_by_project.c.names, ""))

    # Fixed SQL literals let PostgreSQL infer the "char" type for each weight.
    document = (
        func.setweight(title, literal_column("'A'"))
        .op("||")(func.setweight(description, literal_column("'B'")))
        .op("||")(func.setweight(tags, literal_column("'C'")))
    )
    exact_match = or_(title.bool_op("@@")(phrase), description.bool_op("@@")(phrase))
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
        .where(visible, document.bool_op("@@")(any_term))
        .order_by(
            exact_match.desc(),
            func.ts_rank(document, any_term).desc(),
            Project.created_at.desc(),
            Project.id,
        )
    )
    return session.execute(statement).mappings().all()
