import runpy
from copy import deepcopy
from pathlib import Path

import pytest
from app.accounts.users.schemas import UserCreate
from scripts.seed_demo import (
    COMMENT_TEMPLATES,
    EXPECTED_PROJECT_COUNT,
    EXPECTED_USER_COUNT,
    GENERATED_PROJECTS,
    _identities,
    check_database_target,
    check_photo_assets,
    check_storage_target,
    load_projects,
    validate_projects,
)


def test_curated_seed_data_has_expected_volume_and_story_content() -> None:
    projects = load_projects()

    assert len(projects) == 12
    assert len(projects) + len(GENERATED_PROJECTS) == EXPECTED_PROJECT_COUNT
    assert EXPECTED_USER_COUNT == 40
    assert sum(len(project["updates"]) for project in projects) == 48
    assert len(COMMENT_TEMPLATES) == 20
    assert {project["status"] for project in projects} == {"ACTIVE", "COMPLETED"}
    assert all(
        {"PROBLEM", "SOLUTION"}.issubset(
            {update["type"] for update in project["updates"]}
        )
        for project in projects
    )


def test_curated_seed_validator_rejects_missing_solution() -> None:
    projects = deepcopy(load_projects())
    projects[0]["updates"] = [
        update for update in projects[0]["updates"] if update["type"] != "SOLUTION"
    ]

    with pytest.raises(ValueError, match="problem and solution"):
        validate_projects(projects)


def test_photo_preflight_reports_missing_files_and_attribution(tmp_path) -> None:
    projects = load_projects()
    credit_manifest = tmp_path / "credits.json"
    credit_manifest.write_text("{}", encoding="utf-8")
    errors = check_photo_assets(
        projects,
        seed_dir=tmp_path,
        credits_path=credit_manifest,
    )

    assert any("Missing photo file" in error for error in errors)
    assert any(
        "Missing source, creator, or license credit" in error for error in errors
    )


def test_seed_categories_and_hero_owners_exist() -> None:
    migration_path = (
        Path(__file__).parents[1]
        / "alembic"
        / "versions"
        / "b3ea848880d4_seed_categories.py"
    )
    migration = runpy.run_path(str(migration_path))
    available_categories = {item["name"] for item in migration["CATEGORIES"]}
    seeded_categories = {project["category"] for project in load_projects()}
    seeded_categories.update(project[1] for project in GENERATED_PROJECTS)
    usernames = {item["username"] for item in _identities()}

    assert seeded_categories <= available_categories
    assert {project["author"] for project in load_projects()} <= usernames


def test_generated_accounts_pass_registration_validation() -> None:
    for identity in _identities():
        UserCreate(
            username=identity["username"],
            email=f"{identity['username']}@demo.waywo",
            password="validation-only-password",
        )


def test_staging_target_requires_exact_database_and_reset_confirmation() -> None:
    environment = {
        "WAYWO_SEED_TARGET": "staging",
        "WAYWO_STAGING_DATABASE_NAME": "waywo_stage",
        "WAYWO_STAGING_DATABASE_HOST": "db.staging.example",
        "WAYWO_STAGING_DATABASE_PORT": "5432",
    }

    assert (
        check_database_target(
            "seed",
            "postgresql://maker:secret@db.staging.example:5432/waywo_stage",
            environment,
        )
        == "staging"
    )
    with pytest.raises(ValueError, match="must exactly match"):
        check_database_target(
            "seed",
            "postgresql://maker:secret@db.staging.example:5432/waywo",
            environment,
        )
    with pytest.raises(ValueError, match="DATABASE_URL host"):
        check_database_target(
            "seed", "postgresql://maker:secret@localhost/waywo_stage", environment
        )
    with pytest.raises(ValueError, match="WAYWO_ALLOW_STAGING_RESET"):
        check_database_target(
            "reset",
            "postgresql://maker:secret@db.staging.example:5432/waywo_stage",
            environment,
        )

    environment["WAYWO_ALLOW_STAGING_RESET"] = "YES_I_INTEND_TO_WIPE_DEMO_ROWS"
    assert (
        check_database_target(
            "reset",
            "postgresql://maker:secret@db.staging.example:5432/waywo_stage",
            environment,
        )
        == "staging"
    )


def test_production_seed_requires_approval_and_reset_is_forbidden() -> None:
    environment = {
        "WAYWO_SEED_TARGET": "production",
        "WAYWO_PRODUCTION_DATABASE_NAME": "waywo_demo",
        "WAYWO_PRODUCTION_DATABASE_HOST": "db.production.example",
        "WAYWO_PRODUCTION_DATABASE_PORT": "5432",
    }
    database_url = "postgresql://maker:secret@db.production.example:5432/waywo_demo"

    with pytest.raises(ValueError, match="explicit approval"):
        check_database_target("seed", database_url, environment)

    environment["WAYWO_ALLOW_PRODUCTION_SEED"] = "I_HAVE_BACKED_UP_AND_APPROVED"
    assert check_database_target("seed", database_url, environment) == "production"
    with pytest.raises(ValueError, match="restricted to staging"):
        check_database_target("reset", database_url, environment)

    with pytest.raises(ValueError, match="explicit approval"):
        check_database_target("cleanup", database_url, environment)
    environment["WAYWO_ALLOW_PRODUCTION_CLEANUP"] = "I_APPROVE_DEMO_CLEANUP"
    assert check_database_target("cleanup", database_url, environment) == "production"


def test_storage_target_requires_exact_distinct_buckets() -> None:
    environment = {
        "WAYWO_STAGING_R2_ACCOUNT_ID": "staging-account",
        "WAYWO_STAGING_R2_PUBLIC_BUCKET": "waywo-staging-public",
        "WAYWO_STAGING_R2_PRIVATE_BUCKET": "waywo-staging-private",
    }

    check_storage_target(
        "staging",
        "staging-account",
        "waywo-staging-public",
        "waywo-staging-private",
        environment,
    )
    with pytest.raises(ValueError, match="must exactly match"):
        check_storage_target(
            "staging",
            "production-account",
            "waywo-staging-public",
            "waywo-staging-private",
            environment,
        )
    environment["WAYWO_STAGING_R2_PRIVATE_BUCKET"] = "waywo-staging-public"
    with pytest.raises(ValueError, match="must be different"):
        check_storage_target(
            "staging",
            "staging-account",
            "waywo-staging-public",
            "waywo-staging-public",
            environment,
        )
