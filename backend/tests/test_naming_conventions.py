"""Checks the project's naming conventions for database tables, columns and endpoints.

Python identifiers (files, functions, classes, constants) are checked by Pylint's
``invalid-name`` rule instead.
"""

import re

import pytest

from app.core.models_registry import Base
from app.main import app

SNAKE_CASE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
PATH_SEGMENT = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PATH_PARAMETER = re.compile(r"^\{([^}]+)\}$")

# Plural nouns that don't end in "s".
IRREGULAR_PLURALS = {"media", "data", "people", "children"}

TABLES = sorted(Base.metadata.tables.values(), key=lambda table: table.name)
PATHS = sorted(app.openapi()["paths"])


def is_plural(table_name: str) -> bool:
    last_word = table_name.rsplit("_", 1)[-1]
    return last_word.endswith("s") or last_word in IRREGULAR_PLURALS


@pytest.mark.parametrize("table", TABLES, ids=lambda table: table.name)
def test_table_names_are_plural_snake_case(table) -> None:
    assert SNAKE_CASE.match(table.name), f"Table '{table.name}' must be lowercase snake_case"
    assert is_plural(table.name), (
        f"Table '{table.name}' must be a plural noun "
        "(add it to IRREGULAR_PLURALS if it already is one)"
    )


@pytest.mark.parametrize("table", TABLES, ids=lambda table: table.name)
def test_column_names_are_snake_case(table) -> None:
    bad_columns = [column.name for column in table.columns if not SNAKE_CASE.match(column.name)]
    assert not bad_columns, f"Columns of '{table.name}' must be lowercase snake_case: {bad_columns}"


@pytest.mark.parametrize("path", PATHS)
def test_endpoint_paths_are_lowercase(path: str) -> None:
    for segment in filter(None, path.split("/")):
        parameter = PATH_PARAMETER.match(segment)
        if parameter:
            assert SNAKE_CASE.match(parameter.group(1)), (
                f"Path parameter '{segment}' in '{path}' must be snake_case"
            )
        else:
            assert PATH_SEGMENT.match(segment), f"Segment '{segment}' in '{path}' must be lowercase"
