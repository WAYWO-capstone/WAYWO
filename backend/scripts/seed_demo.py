# AI declaration: 50% or more AI-generated
# pylint: disable=import-outside-toplevel,too-many-lines
"""Seed and reset the WAYWO demo community.

Run from backend/ after applying Alembic migrations. The script never creates
schema objects; the staging reset only removes rows owned by @demo.waywo users.
"""

from __future__ import annotations

import argparse
import json
import logging
import mimetypes
import os
import random
import secrets
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[1]
SEED_DIR = BACKEND_DIR / "seed"
PROJECTS_FILE = SEED_DIR / "projects.json"
CREDITS_FILE = SEED_DIR / "assets" / "credits.json"
DEMO_DOMAIN = "demo.waywo"
EXPECTED_USER_COUNT = 40
EXPECTED_PROJECT_COUNT = 40
USER_NAMESPACE = uuid.UUID("a5f2d86c-5726-4f82-a72b-0be5b3457726")
logger = logging.getLogger("seed_demo")


COMMUNITY_IDENTITIES = (
    ("nadiya_chen", "Nadiya", "Chen", "small-space gardening"),
    ("marcus_reed", "Marcus", "Reed", "old bicycles and careful repairs"),
    ("elena_vasquez", "Elena", "Vasquez", "small furniture and joinery"),
    ("owen_murphy", "Owen", "Murphy", "camping gear and practical electronics"),
    ("priya_shah", "Priya", "Shah", "kitchen experiments and fermentation"),
    ("theo_bennett", "Theo", "Bennett", "camera accessories and 3D printing"),
    ("cass_wong", "Cass", "Wong", "lighting, reclaimed materials, and repair"),
    ("amara_okafor", "Amara", "Okafor", "music electronics and small instruments"),
    ("jules_martin", "Jules", "Martin", "bookbinding and printmaking"),
    ("milo_kim", "Milo", "Kim", "ceramics and coffee"),
    ("rowan_price", "Rowan", "Price", "woodworking and shop jigs"),
    ("sana_ali", "Sana", "Ali", "sewing and outdoor clothing"),
    ("ben_foster", "Ben", "Foster", "home repairs and tool restoration"),
    ("imani_brooks", "Imani", "Brooks", "native plants and balcony gardens"),
    ("leo_garcia", "Leo", "Garcia", "microcontrollers and sensors"),
    ("maya_patel", "Maya", "Patel", "paper craft and book arts"),
    ("ethan_cole", "Ethan", "Cole", "bicycles and commuting"),
    ("noor_hassan", "Noor", "Hassan", "ceramics and glaze tests"),
    ("finn_walker", "Finn", "Walker", "camping equipment and repairs"),
    ("tessa_brown", "Tessa", "Brown", "furniture restoration"),
    ("kai_thompson", "Kai", "Thompson", "3D printing and accessible design"),
    ("lucia_romero", "Lucia", "Romero", "sewing and textile reuse"),
    ("samir_khan", "Samir", "Khan", "audio gear and music tools"),
    ("ivy_cooper", "Ivy", "Cooper", "home organization and small builds"),
    ("andre_dubois", "Andre", "Dubois", "metalworking and bicycle parts"),
    ("zoe_mitchell", "Zoe", "Mitchell", "painting and home decor"),
    ("rafa_silva", "Rafa", "Silva", "kitchen tools and woodworking"),
    ("grace_liu", "Grace", "Liu", "electronics and repairable devices"),
    ("morgan_bell", "Morgan", "Bell", "gardening and outdoor projects"),
    ("devon_hughes", "Devon", "Hughes", "leatherworking and everyday carry"),
    ("aisha_jones", "Aisha", "Jones", "kids' learning projects"),
    ("peter_novak", "Peter", "Novak", "model making and miniature painting"),
    ("riley_ward", "Riley", "Ward", "home audio and speaker cabinets"),
    ("yuki_sato", "Yuki", "Sato", "sewing, mending, and visible repair"),
    ("caleb_young", "Caleb", "Young", "small engines and workshop tools"),
    ("dina_karim", "Dina", "Karim", "lighting and home improvement"),
    ("alex_morgan", "Alex", "Morgan", "software tools for makers"),
    ("jamie_baker", "Jamie", "Baker", "upcycling and furniture"),
)

BIOS = (
    "I like making useful things, keeping notes, and learning from the first version.",
    "Weekend maker with a soft spot for repairable designs and well-labeled parts.",
    "Trying small experiments before committing to a big build.",
    "I share the failures too; they usually save someone else an afternoon.",
    "Mostly working with reclaimed materials and whatever fits in a small workspace.",
    "Curious about practical design, patient troubleshooting, and good coffee.",
)

GENERATED_PROJECTS = (
    (
        "A wall-mounted tool rail for a tiny workshop",
        "Tools & Workshop",
        "Woodworking",
        "tool rail",
        "The first hooks let long tools swing into the bench area.",
        "A deeper cleat and staggered hooks keep handles clear.",
        ("workshop", "storage", "wood"),
    ),
    (
        "A bedside shelf that hides its charging cables",
        "Furniture",
        "bedside shelf",
        "cable routing",
        "The cable opening was visible from the doorway and collected dust.",
        "A recessed channel and removable back panel make the wiring tidy and serviceable.",
        ("furniture", "storage", "cables"),
    ),
    (
        "A quiet fan controller for the seed-starting shelf",
        "Electronics",
        "fan controller",
        "sensor placement",
        "The sensor read the warm lamp instead of the air around the seedlings.",
        "A shaded sensor mount and a slower sampling interval gave stable readings.",
        ("electronics", "gardening", "sensors"),
    ),
    (
        "A fold-flat balcony herb rack",
        "Gardening & Landscaping",
        "herb rack",
        "drainage",
        "Water pooled on the lower shelf after a heavy watering.",
        "Slatted trays and a removable drip pan let the rack dry between cycles.",
        ("garden", "balcony", "wood"),
    ),
    (
        "A reusable canvas lunch wrap with a snap closure",
        "Sewing & Garment Making",
        "lunch wrap",
        "closure placement",
        "The first snap sat under the food and made the wrap awkward to fold.",
        "Moving the snap to the outer corner keeps the food area flat.",
        ("sewing", "reusable", "fabric"),
    ),
    (
        "A compact soldering station organizer",
        "Tools & Workshop",
        "soldering organizer",
        "tip clearance",
        "The iron holder sat too close to the printed parts tray.",
        "A metal sleeve and a wider heat gap keep the hot tool away from storage.",
        ("workshop", "electronics", "organization"),
    ),
    (
        "A rain cover for a front bicycle basket",
        "Bicycles & Mobility",
        "basket cover",
        "water pooling",
        "The flat top held a puddle that seeped through the basket seams.",
        "A shallow dome and taped darts shed water toward the sides.",
        ("bicycle", "sewing", "commuting"),
    ),
    (
        "A modular spice drawer insert from offcuts",
        "Kitchen & Cooking",
        "spice insert",
        "jar tipping",
        "Narrow jars tipped when the drawer stopped quickly.",
        "Angled dividers and a grippy liner keep the jars upright.",
        ("kitchen", "woodworking", "storage"),
    ),
    (
        "A clip-on reading light for a bunk bed",
        "Lighting",
        "reading light",
        "glare",
        "The bare LED was bright enough to bother the person in the lower bunk.",
        "A deeper shade and a warm diffuser point the light onto the page.",
        ("lighting", "3d-printing", "bedroom"),
    ),
    (
        "A hand-stitched leather cable pouch",
        "Leatherworking",
        "cable pouch",
        "corner wear",
        "The sharp folded corners wore through after a week in a backpack.",
        "Rounded gussets and a stitched reinforcement patch spread the load.",
        ("leather", "sewing", "travel"),
    ),
    (
        "A simple sensor to track workshop humidity",
        "Smart Home & IoT",
        "humidity sensor",
        "false spikes",
        "Opening the workshop door created noisy readings that made the chart hard to use.",
        "A rolling median and a short settling period distinguish ventilation from a real trend.",
        ("iot", "electronics", "sensors"),
    ),
    (
        "A compact riser for a desktop speaker pair",
        "Audio & Music",
        "speaker riser",
        "desk vibration",
        "The first thin pads transmitted bass vibration straight into the desk.",
        "A denser isolation layer and wider feet reduced the resonance.",
        ("audio", "woodworking", "desk"),
    ),
    (
        "A repair stand for small tabletop projects",
        "Tools & Workshop",
        "repair stand",
        "slipping workpiece",
        "The smooth jaws could not hold a curved object without over-tightening.",
        "Replaceable cork-faced inserts grip gently and conform to different shapes.",
        ("workshop", "tools", "repair"),
    ),
    (
        "A paper organizer for a shared family desk",
        "Paper Crafts & Printing",
        "paper organizer",
        "paper curl",
        "The narrow slots curled larger sheets and made them hard to remove.",
        "Wider angled dividers and a front finger notch handle mixed paper sizes.",
        ("paper", "organization", "desk"),
    ),
    (
        "A removable dog-bowl stand for travel",
        "Pets & Animals",
        "bowl stand",
        "wobble",
        "The lightweight stand shifted when the dog nudged the bowl.",
        "A wider footprint and silicone feet keep it steady on smooth floors.",
        ("pets", "woodworking", "travel"),
    ),
    (
        "A low-profile planter for a sunny windowsill",
        "Gardening & Landscaping",
        "windowsill planter",
        "uneven drainage",
        "The end plants dried out sooner than the middle ones.",
        "A shallow reservoir with separated wicking channels evens moisture across the box.",
        ("garden", "planter", "wood"),
    ),
    (
        "A protective sleeve for a pocket audio recorder",
        "Sewing & Garment Making",
        "recorder sleeve",
        "button pressure",
        "The snug first sleeve pressed the record button inside a bag.",
        "A floating front panel and a short zipper stop keep pressure off the controls.",
        ("sewing", "audio", "travel"),
    ),
    (
        "A simple wall clock with a replaceable face",
        "Home Decor",
        "wall clock",
        "hand clearance",
        "The second hand brushed the paper face after the case was assembled.",
        "A spacer ring and a stiffer face plate preserve clearance through the full rotation.",
        ("home", "woodworking", "clock"),
    ),
    (
        "A foldable sketching board for park visits",
        "Painting & Drawing",
        "sketching board",
        "board flex",
        "The thin board flexed when clipped to a bench.",
        "A shallow aluminum edge stiffens the panel without adding much weight.",
        ("art", "outdoors", "wood"),
    ),
    (
        "A small drawer for a 3D printer's spare nozzles",
        "3D Printing",
        "nozzle drawer",
        "parts mixing",
        "Nozzles from different sizes kept getting mixed together.",
        "Labeled removable trays separate sizes and leave room for a cleaning pin.",
        ("3d-printing", "organization", "tools"),
    ),
    (
        "A magnetic holder for a kitchen timer",
        "Kitchen & Cooking",
        "timer holder",
        "magnet slip",
        "The holder slid down the refrigerator when the timer was pressed.",
        "A wider magnet array and a textured backing resist the sideways push.",
        ("kitchen", "3d-printing", "home"),
    ),
    (
        "A hand-carved replacement knob for a vintage radio",
        "Upcycling & Repurposing",
        "radio knob",
        "shaft fit",
        "The first socket was loose on the radio's nonstandard shaft.",
        "A split collet and a small set screw make the replacement removable and secure.",
        ("upcycling", "woodworking", "radio"),
    ),
    (
        "A lightweight camp utensil roll",
        "Outdoors & Camping",
        "utensil roll",
        "loose tools",
        "The pockets let long utensils slide out when the roll was hung vertically.",
        "A shorter flap and elastic keeper secure the handles without extra bulk.",
        ("camping", "sewing", "outdoors"),
    ),
    (
        "A wall hook set cast from recycled aluminum",
        "Metalworking & Welding",
        "wall hooks",
        "rough edges",
        "The first castings had sharp edges near the mounting holes.",
        "Filing a larger radius and adding a simple sanding jig made the edges consistent.",
        ("metalworking", "recycling", "workshop"),
    ),
    (
        "A USB-powered status light for a home server",
        "Software & Coding",
        "status light",
        "missed alerts",
        "The initial color-only signal was hard to notice during the day.",
        "Distinct blink patterns and a quiet desktop notification make status changes clearer.",
        ("software", "electronics", "home-server"),
    ),
    (
        "A removable liner for a market tote",
        "Sewing & Garment Making",
        "tote liner",
        "liner bunching",
        "The loose liner folded into the corners and made groceries unstable.",
        "Four short anchor tabs keep it in place while still allowing removal for washing.",
        ("sewing", "reuse", "bags"),
    ),
    (
        "A small parts tray for model painting",
        "Toys, Games & Models",
        "parts tray",
        "paint contamination",
        "Wet paint transferred between parts in the crowded tray.",
        "Raised dividers and a removable drying rack separate wet pieces.",
        ("models", "painting", "3d-printing"),
    ),
    (
        "A repairable foot pedal for a sewing machine",
        "Sewing & Garment Making",
        "foot pedal",
        "intermittent contact",
        "A worn strain relief let the cable flex at the connector.",
        "A replacement grommet and cable clamp keep movement away from the electrical joint.",
        ("sewing", "repair", "electronics"),
    ),
)

COMMENT_TEMPLATES = (
    "What made you choose {detail} for this build?",
    "Did you test another approach to {detail} before settling on this?",
    "How has {detail} held up after using the project for a while?",
    "Would you change anything about {detail} on a second version?",
    "What was the trickiest part of getting {detail} right?",
    "Could you share a little more about how you measured {detail}?",
    "How did you decide which materials to use for {detail}?",
    "Did you make a small prototype for {detail} first?",
    "What tools did you find most useful while working on {detail}?",
    "Is there a maintenance step you recommend for {detail}?",
    "How much time did you spend iterating on {detail}?",
    "I like the detail around {detail}. Was that part of the original plan?",
    "What would you recommend to someone trying {detail} for the first time?",
    "Did temperature or weather affect your tests of {detail}?",
    "How did you keep {detail} accessible for repairs?",
    "What source did you use to learn more about {detail}?",
    "Was there a trade-off you had to make with {detail}?",
    "How did you check that {detail} was safe and reliable?",
    "Could you post a close-up of {detail} in a future update?",
    "What is the next experiment you want to try with {detail}?",
)

OWNER_REPLIES = (
    "Thanks for asking! I chose {detail} after the first test made the trade-off pretty clear.",
    "Good question. I am keeping notes on {detail} and will add the next result to the project.",
    "I appreciate the suggestion. The current version of {detail} is still easy to adjust.",
    "That was a useful lesson from the prototype: {detail} needed more testing than I expected.",
)


def load_projects(path: Path = PROJECTS_FILE) -> list[dict[str, Any]]:
    """Load and validate the curated projects without requiring app settings."""

    try:
        projects = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read curated projects at {path}: {exc}") from exc
    validate_projects(projects)
    return projects


def validate_projects(projects: Any) -> None:
    if not isinstance(projects, list) or not 10 <= len(projects) <= 15:
        raise ValueError("Curated seed data must contain 10–15 hero projects.")
    slugs: set[str] = set()
    for project in projects:
        _validate_project(project, slugs)


def _validate_project(project: Any, slugs: set[str]) -> None:
    required = {
        "slug",
        "author",
        "title",
        "summary",
        "description",
        "category",
        "tags",
        "status",
        "discussion_terms",
        "updates",
        "resources",
    }
    if not isinstance(project, dict) or not required.issubset(project):
        raise ValueError("Each hero project must include all required fields.")
    slug = project["slug"]
    if slug in slugs:
        raise ValueError(f"Duplicate project slug: {slug}")
    slugs.add(slug)
    if project["status"] not in {"ACTIVE", "COMPLETED"}:
        raise ValueError(f"Unsupported hero status for {slug}")
    _validate_project_updates(slug, project["updates"])
    _validate_project_resources(slug, project["resources"])


def _validate_project_updates(slug: str, updates: Any) -> None:
    if not isinstance(updates, list) or not 3 <= len(updates) <= 8:
        raise ValueError(f"{slug} must have 3–8 updates.")
    if any(not isinstance(item, dict) for item in updates):
        raise ValueError(f"Invalid update entry in {slug}.")
    update_by_slug = {item.get("slug"): item for item in updates}
    if len(update_by_slug) != len(updates):
        raise ValueError(f"Duplicate update slug in {slug}.")
    update_types = {item.get("type") for item in updates}
    if not {"PROBLEM", "SOLUTION"}.issubset(update_types):
        raise ValueError(f"{slug} needs a problem and solution update.")
    if any(not item.get("image") for item in updates):
        raise ValueError(f"Every update in {slug} needs a photo path.")
    for update in updates:
        if update.get("type") == "SOLUTION":
            problem = update_by_slug.get(update.get("solves"))
            if problem is None or problem.get("type") != "PROBLEM":
                raise ValueError(f"Every solution in {slug} must link to a problem.")
    days = [item.get("days_ago") for item in updates]
    if any(not isinstance(day, int) or day < 0 for day in days):
        raise ValueError(f"Invalid update timestamp in {slug}.")
    if days != sorted(days, reverse=True):
        raise ValueError(f"Updates in {slug} must be newest last.")


def _validate_project_resources(slug: str, resources: Any) -> None:
    if not isinstance(resources, list) or not 1 <= len(resources) <= 2:
        raise ValueError(f"{slug} must have 1–2 downloadable resources.")
    for resource in resources:
        if not isinstance(resource, dict) or not all(
            resource.get(field)
            for field in ("filename", "title", "description", "content")
        ):
            raise ValueError(f"Incomplete downloadable resource in {slug}.")


def referenced_photos(projects: list[dict[str, Any]]) -> set[str]:
    return {update["image"] for project in projects for update in project["updates"]}


def check_photo_assets(
    projects: list[dict[str, Any]],
    *,
    seed_dir: Path = SEED_DIR,
    credits_path: Path = CREDITS_FILE,
) -> list[str]:
    """Return missing files or attribution entries; never substitutes placeholders."""

    errors: list[str] = []
    try:
        credit_entries = json.loads(credits_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Cannot read media credits {credits_path}: {exc}"]
    if not isinstance(credit_entries, dict):
        return ["Media credits must be a JSON object keyed by photo path."]

    from PIL import Image, UnidentifiedImageError

    for relative in sorted(referenced_photos(projects)):
        file_path = (seed_dir / relative).resolve()
        if not file_path.is_relative_to(seed_dir.resolve()):
            errors.append(f"Photo path escapes the seed directory: {relative}")
            continue
        if not file_path.is_file():
            errors.append(f"Missing photo file: {relative}")
        else:
            try:
                with Image.open(file_path) as image:
                    if image.format not in {"JPEG", "PNG", "WEBP"}:
                        errors.append(f"Unsupported photo format: {relative}")
                    image.verify()
            except (OSError, UnidentifiedImageError) as exc:
                errors.append(f"Invalid photo file {relative}: {exc}")
        credit = credit_entries.get(relative)
        if not isinstance(credit, dict) or not all(
            isinstance(credit.get(field), str) and credit[field].strip()
            for field in ("source_url", "creator", "license")
        ):
            errors.append(f"Missing source, creator, or license credit: {relative}")
    return errors


def check_database_target(
    action: str,
    database_url: str,
    environ: dict[str, str] | os._Environ[str],
) -> str:
    """Require explicit environment and exact database-name confirmation."""

    from sqlalchemy.engine import make_url

    target = environ.get("WAYWO_SEED_TARGET")
    if target not in {"staging", "production"}:
        raise ValueError("Set WAYWO_SEED_TARGET to staging or production.")
    if action == "reset" and target != "staging":
        raise ValueError("The demo reset command is restricted to staging.")
    expected_variable = (
        "WAYWO_STAGING_DATABASE_NAME"
        if target == "staging"
        else "WAYWO_PRODUCTION_DATABASE_NAME"
    )
    expected_name = environ.get(expected_variable)
    database = make_url(database_url)
    actual_name = database.database
    if not expected_name or actual_name != expected_name:
        raise ValueError(
            f"{expected_variable} must exactly match the database name "
            f"from DATABASE_URL (actual: {actual_name!r})."
        )
    target_prefix = "WAYWO_STAGING" if target == "staging" else "WAYWO_PRODUCTION"
    expected_host = environ.get(f"{target_prefix}_DATABASE_HOST")
    expected_port = environ.get(f"{target_prefix}_DATABASE_PORT")
    actual_port = database.port or (
        5432 if database.drivername.startswith("postgres") else None
    )
    if not expected_host or database.host != expected_host:
        raise ValueError(
            f"{target_prefix}_DATABASE_HOST must exactly match the DATABASE_URL host."
        )
    if not expected_port or actual_port is None or str(actual_port) != expected_port:
        raise ValueError(
            f"{target_prefix}_DATABASE_PORT must exactly match the DATABASE_URL port."
        )
    _confirm_database_action(action, target, environ)
    return target


def _confirm_database_action(
    action: str,
    target: str,
    environ: dict[str, str] | os._Environ[str],
) -> None:
    if action == "reset" and environ.get("WAYWO_ALLOW_STAGING_RESET") != (
        "YES_I_INTEND_TO_WIPE_DEMO_ROWS"
    ):
        raise ValueError(
            "Set WAYWO_ALLOW_STAGING_RESET=YES_I_INTEND_TO_WIPE_DEMO_ROWS "
            "to confirm staging demo-data removal."
        )
    if action == "cleanup" and target == "staging":
        confirmation = environ.get("WAYWO_ALLOW_STAGING_CLEANUP")
        if confirmation != "I_APPROVE_DEMO_CLEANUP":
            raise ValueError(
                "Staging cleanup requires WAYWO_ALLOW_STAGING_CLEANUP="
                "I_APPROVE_DEMO_CLEANUP."
            )
    if target == "production" and action == "seed":
        confirmation = environ.get("WAYWO_ALLOW_PRODUCTION_SEED")
        if confirmation != "I_HAVE_BACKED_UP_AND_APPROVED":
            raise ValueError(
                "Production seeding requires WAYWO_ALLOW_PRODUCTION_SEED="
                "I_HAVE_BACKED_UP_AND_APPROVED after backup and explicit approval."
            )
    if target == "production" and action == "cleanup":
        confirmation = environ.get("WAYWO_ALLOW_PRODUCTION_CLEANUP")
        if confirmation != "I_APPROVE_DEMO_CLEANUP":
            raise ValueError(
                "Production cleanup requires explicit approval via "
                "WAYWO_ALLOW_PRODUCTION_CLEANUP=I_APPROVE_DEMO_CLEANUP."
            )


def check_storage_target(
    target: str,
    account_id: str,
    public_bucket: str,
    private_bucket: str,
    environ: dict[str, str] | os._Environ[str],
) -> None:
    target_prefix = "WAYWO_STAGING" if target == "staging" else "WAYWO_PRODUCTION"
    expected_account = environ.get(f"{target_prefix}_R2_ACCOUNT_ID")
    expected_public = environ.get(f"{target_prefix}_R2_PUBLIC_BUCKET")
    expected_private = environ.get(f"{target_prefix}_R2_PRIVATE_BUCKET")
    if not expected_account or account_id != expected_account:
        raise ValueError(
            f"{target_prefix}_R2_ACCOUNT_ID must exactly match R2_ACCOUNT_ID."
        )
    if not expected_public or public_bucket != expected_public:
        raise ValueError(
            f"{target_prefix}_R2_PUBLIC_BUCKET must exactly match R2_BUCKET_NAME."
        )
    if not expected_private or private_bucket != expected_private:
        raise ValueError(
            f"{target_prefix}_R2_PRIVATE_BUCKET must exactly match "
            "R2_PRIVATE_BUCKET_NAME."
        )
    if public_bucket == private_bucket:
        raise ValueError("Public and private R2 buckets must be different.")


# pylint: disable=too-many-branches
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validate_command = commands.add_parser(
        "validate", help="validate curated data and list required media placeholders"
    )
    validate_command.add_argument(
        "--data-only",
        action="store_true",
        help="validate project structure without requiring photos and credits",
    )
    commands.add_parser("seed", help="add demo data without deleting existing rows")
    commands.add_parser(
        "reset", help="remove demo-owned data and reseed staging (never production)"
    )
    commands.add_parser("cleanup", help="remove demo-owned data without reseeding")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        projects = load_projects()
        if args.command == "validate":
            if not args.data_only:
                errors = check_photo_assets(projects)
                if errors:
                    print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
                    return 1
            print(
                f"Validated {len(projects)} hero projects, "
                f"{sum(len(project['updates']) for project in projects)} updates, "
                f"and {sum(len(project['resources']) for project in projects)} resources."
            )
            return 0

        if args.command in {"seed", "reset"}:
            asset_errors = check_photo_assets(projects)
            if asset_errors:
                raise ValueError(
                    "Photo assets or credits are incomplete:\n"
                    + "\n".join(f"- {error}" for error in asset_errors)
                )
        return run_database_command(args.command, projects)
    except (ValueError, RuntimeError) as exc:
        logger.error("%s", exc)
        return 2


def run_database_command(command: str, projects: list[dict[str, Any]]) -> int:
    from app.core.config import settings
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    target = check_database_target(command, settings.database_url, os.environ)
    check_storage_target(
        target,
        settings.r2_account_id,
        settings.r2_bucket_name,
        settings.r2_private_bucket_name,
        os.environ,
    )
    _assert_schema_current(settings.database_url)
    if target == "staging" and command in {"seed", "reset"}:
        for account in ("MAKER", "NEWUSER"):
            if not os.environ.get(f"WAYWO_DEMO_{account}_PASSWORD"):
                raise ValueError(
                    f"Set WAYWO_DEMO_{account}_PASSWORD through the staging "
                    "environment before seeding."
                )

    engine = create_engine(settings.database_url)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    try:
        if command == "reset":
            storage = _new_storage()
            removed = cleanup_demo_data(sessions, storage)
            print(f"Removed {removed} seeded demo accounts and their owned data.")
        elif command == "cleanup":
            storage = _new_storage()
            removed = cleanup_demo_data(sessions, storage)
            print(f"Removed {removed} seeded demo accounts and their owned data.")
            return 0
        elif _already_seeded(sessions):
            print("Demo data is already present; no rows were changed.")
            return 0

        seed_demo_data(sessions, projects, target=target)
        print(
            "Demo seed complete: 40 users, 40 projects, 48 hero update photos, "
            "12 build-note downloads, comments, replies, and creator follows."
        )
        return 0
    finally:
        engine.dispose()


def _assert_schema_current(database_url: str) -> None:
    from alembic.config import Config
    from alembic.runtime.migration import MigrationContext
    from alembic.script import ScriptDirectory
    from sqlalchemy import create_engine

    config = Config(str(BACKEND_DIR / "alembic.ini"))
    scripts = ScriptDirectory.from_config(config)
    expected = set(scripts.get_heads())
    engine = create_engine(database_url)
    try:
        with engine.connect() as connection:
            current = set(MigrationContext.configure(connection).get_current_heads())
    finally:
        engine.dispose()
    if current != expected:
        raise RuntimeError(
            "Database schema is not at the current Alembic head. From backend/, "
            "run `alembic upgrade head` before seeding; the seed command does "
            "not run migrations."
        )


def _new_storage():
    from app.media.service import ObjectStorage

    return ObjectStorage()


def _already_seeded(session_factory) -> bool:
    from app.accounts.users.models import User
    from app.projects.project.models import Project
    from sqlalchemy import func, select

    with session_factory() as session:
        demo_ids = select(User.id).where(User.email.like(f"%@{DEMO_DOMAIN}"))
        user_count = (
            session.scalar(select(func.count()).select_from(demo_ids.subquery())) or 0
        )
        project_count = (
            session.scalar(
                select(func.count())
                .select_from(Project)
                .where(Project.author_id.in_(demo_ids))
            )
            or 0
        )
    if user_count == 0:
        return False
    if user_count == EXPECTED_USER_COUNT and project_count >= EXPECTED_PROJECT_COUNT:
        return True
    raise RuntimeError(
        "Found a partial or unexpected @demo.waywo seed. Review it and use the "
        "guarded staging reset before trying again."
    )


def _user_id(username: str) -> uuid.UUID:
    return uuid.uuid5(USER_NAMESPACE, username)


def _identities() -> list[dict[str, str]]:
    identities = [
        {
            "username": "demo_maker",
            "name": "Alex Rivera",
            "specialty": "small electronics and repairable designs",
            "bio": (
                "I build practical things, keep notes on the prototypes, "
                "and share what did not work."
            ),
        },
        {
            "username": "demo_newuser",
            "name": "Sam Taylor",
            "specialty": "new maker",
            "bio": "New here and looking around for a first project to try.",
        },
    ]
    identities.extend(
        {
            "username": username,
            "name": f"{first} {last}",
            "specialty": specialty,
            "bio": (
                f"{random.Random(username).choice(BIOS)} "
                f"Usually working on {specialty}."
            ),
        }
        for username, first, last, specialty in COMMUNITY_IDENTITIES
    )
    if len(identities) != EXPECTED_USER_COUNT:
        raise RuntimeError(
            "The generated community identity list must contain 40 users."
        )
    return identities


def _avatar_png(name: str, username: str) -> bytes:
    from io import BytesIO

    from PIL import Image, ImageDraw, ImageFont

    rng = random.Random(username)
    color = tuple(rng.randint(70, 190) for _ in range(3))
    image = Image.new("RGB", (256, 256), (248, 246, 240))
    draw = ImageDraw.Draw(image)
    draw.ellipse((18, 18, 238, 238), fill=color)
    initials = "".join(part[0] for part in name.split()[:2]).upper()
    font = ImageFont.load_default(size=92)
    bounds = draw.textbbox((0, 0), initials, font=font)
    position = (
        (256 - (bounds[2] - bounds[0])) // 2,
        (256 - (bounds[3] - bounds[1])) // 2 - bounds[1],
    )
    draw.text(position, initials, fill=(255, 255, 255), font=font)
    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()


# pylint: disable=too-many-locals
def _create_users(session_factory, storage, target: str, now: datetime) -> None:
    from app.accounts.auth.models import UserCredential
    from app.accounts.auth.security import hash_password
    from app.accounts.users.models import Profile, User
    from app.accounts.users.schemas import UserCreate

    identities = _identities()
    profile_keys: dict[str, str] = {}
    try:
        for item in identities:
            user_id = _user_id(item["username"])
            profile_keys[item["username"]] = storage.upload_profile_picture(
                user_id,
                _avatar_png(item["name"], item["username"]),
                "image/png",
            )

        with session_factory.begin() as session:
            for index, item in enumerate(identities):
                username = item["username"]
                email = f"{username}@{DEMO_DOMAIN}"
                # Validate account fields with the registration schema.
                login_password = (
                    os.environ.get("WAYWO_DEMO_MAKER_PASSWORD")
                    if username == "demo_maker" and target == "staging"
                    else os.environ.get("WAYWO_DEMO_NEWUSER_PASSWORD")
                    if username == "demo_newuser" and target == "staging"
                    else secrets.token_urlsafe(32)
                )
                validated = UserCreate(
                    username=username,
                    email=email,
                    password=login_password or secrets.token_urlsafe(32),
                )
                user_id = _user_id(username)
                user = User(
                    id=user_id,
                    username=validated.username,
                    email=str(validated.email),
                    created_at=now - timedelta(days=20 + (index * 4) % 160),
                )
                session.add(user)
                session.add(
                    Profile(
                        user_id=user_id,
                        bio=item["bio"],
                        profile_picture_key=profile_keys[username],
                    )
                )
                if username in {"demo_maker", "demo_newuser"}:
                    session.add(
                        UserCredential(
                            user_id=user_id,
                            password_hash=hash_password(validated.password),
                        )
                    )
            session.flush()
    except Exception:
        for key in profile_keys.values():
            storage.delete_object(
                # Profile pictures are stored in the public bucket.
                _public_bucket(),
                key,
            )
        raise


def _public_bucket() -> str:
    from app.core.config import settings

    return settings.r2_bucket_name


# pylint: disable=too-many-arguments,too-many-locals,too-many-positional-arguments
def _upload_verified_file(
    session_factory,
    storage,
    processor,
    owner_id: uuid.UUID,
    filename: str,
    content: bytes,
    kind,
) -> uuid.UUID:
    import httpx
    from app.media.enums import UploadStatus
    from app.media.models import FileAsset
    from app.media.repository import FileAssetRepository
    from app.media.schemas import UploadCreate
    from app.media.service import UploadService

    mime_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    with session_factory.begin() as session:
        created = UploadService(FileAssetRepository(session), storage).create(
            owner_id,
            UploadCreate(
                kind=kind,
                filename=filename,
                size=len(content),
                mime_type=mime_type,
            ),
        )
    try:
        response = httpx.put(
            created.url,
            content=content,
            headers=created.headers,
            timeout=60.0,
        )
        response.raise_for_status()
        with session_factory.begin() as session:
            completed = UploadService(FileAssetRepository(session), storage).complete(
                owner_id, created.upload_id
            )
        if completed.needs_processing:
            processor.process(created.upload_id)
        with session_factory() as session:
            asset = session.get(FileAsset, created.upload_id)
            if asset is None or asset.status != UploadStatus.READY:
                raise RuntimeError(
                    f"Upload did not become READY: {filename} "
                    f"(status={None if asset is None else asset.status})"
                )
        return created.upload_id
    except Exception:
        from app.media.service import stored_locations

        with session_factory() as session:
            asset = session.get(FileAsset, created.upload_id)
            locations = stored_locations(asset) if asset is not None else []
        with session_factory.begin() as session:
            asset = session.get(FileAsset, created.upload_id)
            if asset is not None:
                session.delete(asset)
        for location in locations:
            storage.delete_object(location.bucket, location.key)
        raise


def _upload_hero_assets(session_factory, storage) -> dict[str, uuid.UUID]:
    from app.media.enums import UploadKind
    from app.media.processing import UploadProcessor

    projects = load_projects()
    processor = UploadProcessor(session_factory, storage)
    uploaded: dict[str, uuid.UUID] = {}
    for project in projects:
        owner_id = _user_id(project["author"])
        for update in project["updates"]:
            relative = update["image"]
            path = (SEED_DIR / relative).resolve()
            uploaded[relative] = _upload_verified_file(
                session_factory,
                storage,
                processor,
                owner_id,
                path.name,
                path.read_bytes(),
                UploadKind.UPDATE_MEDIA,
            )
        for resource in project["resources"]:
            filename = resource["filename"]
            uploaded[f"{project['slug']}:{filename}"] = _upload_verified_file(
                session_factory,
                storage,
                processor,
                owner_id,
                filename,
                resource["content"].encode("utf-8"),
                UploadKind.RESOURCE,
            )
    return uploaded


def _generated_update_payloads(project: dict[str, Any]):
    from app.projects.updates.enums import UpdateType

    issue = project["issue"]
    detail = project["detail"]
    solution = project["solution"]
    return [
        {
            "slug": "first-prototype",
            "title": f"First prototype: {project['detail']}",
            "type": UpdateType.PROGRESS,
            "days_ago": 70,
            "body": (
                f"I started with a small prototype for {detail} and checked the "
                f"fit before committing to the full build. {project['summary']}"
            ),
        },
        {
            "slug": "first-problem",
            "title": f"An issue showed up with {detail}",
            "type": UpdateType.PROBLEM,
            "days_ago": 49,
            "body": issue,
        },
        {
            "slug": "revision",
            "title": f"Revising the {detail}",
            "type": UpdateType.SOLUTION,
            "days_ago": 22,
            "body": solution,
            "solves": "first-problem",
        },
    ]


# pylint: disable=too-many-locals,too-many-branches,too-many-statements
def _seed_rows(
    session_factory,
    projects: list[dict[str, Any]],
    media_ids: dict[str, uuid.UUID],
    now: datetime,
    storage,
) -> tuple[int, int, int]:
    from app.accounts.users.models import User
    from app.feed_items.comments.repository import CommentRepository
    from app.feed_items.comments.service import CommentService
    from app.media.repository import FileAssetRepository
    from app.media.service import UploadService
    from app.projects.project.enums import ProjectStatus
    from app.projects.project.models import Category
    from app.projects.project.repository import ProjectRepository
    from app.projects.project.schemas import ProjectCreate, ProjectStatusUpdate
    from app.projects.project.service import ProjectService
    from app.projects.resources.repository import ResourceRepository
    from app.projects.resources.schemas import ResourceCreate
    from app.projects.resources.service import ResourceService
    from app.projects.updates.enums import UpdateReferenceReason, UpdateType
    from app.projects.updates.media.repository import UpdateMediaRepository
    from app.projects.updates.media.service import UpdateMediaService
    from app.projects.updates.models import Update
    from app.projects.updates.repository import UpdateRepository
    from app.projects.updates.schemas import UpdateCreate, UpdateReferenceCreate
    from app.projects.updates.service import UpdateService
    from app.social.models import CreatorFollow
    from sqlalchemy import select

    rng = random.Random(913_407)
    with session_factory.begin() as session:
        users = {
            item["username"]: session.get(User, _user_id(item["username"]))
            for item in _identities()
        }
        if any(user is None for user in users.values()):
            raise RuntimeError(
                "Seed user accounts were not created before project data."
            )
        categories = {
            category.name: category.id
            for category in session.scalars(select(Category)).all()
        }
        owner_ids = {username: user.id for username, user in users.items()}
        owner_ids["demo_maker"] = _user_id("demo_maker")
        project_service = ProjectService(ProjectRepository(session))
        update_repository = UpdateRepository(session)
        upload_service = UploadService(FileAssetRepository(session), storage)
        comments_service = CommentService(CommentRepository(session))
        media_service = UpdateMediaService(
            UpdateMediaRepository(session),
            update_repository,
            ProjectRepository(session),
            upload_service,
        )
        update_service = UpdateService(
            update_repository,
            ProjectRepository(session),
            media_service,
            comments_service,
        )
        resource_service = ResourceService(
            ResourceRepository(session), ProjectRepository(session), upload_service
        )
        created_projects = []
        hero_owners = {item["author"] for item in projects}
        missing_owners = hero_owners - set(owner_ids)
        if missing_owners:
            raise ValueError(f"Unknown hero project owners: {sorted(missing_owners)}")

        for data in projects:
            category_id = categories.get(data["category"])
            if category_id is None:
                raise ValueError(
                    f"Missing category {data['category']!r}; run `alembic upgrade head`."
                )
            project_payload = ProjectCreate(
                title=data["title"],
                summary=data["summary"],
                description=data["description"],
                category_id=category_id,
                tags=data["tags"],
            )
            project = project_service.create_project(
                owner_ids[data["author"]], project_payload
            )
            project_service.publish_project(project.id, owner_ids[data["author"]])
            if data["status"] == "COMPLETED":
                project_service.update_status(
                    project.id,
                    owner_ids[data["author"]],
                    ProjectStatusUpdate(status=ProjectStatus.COMPLETED),
                )

            update_ids = {}
            created_updates = []
            for update in data["updates"]:
                references = []
                if update.get("solves"):
                    references.append(
                        UpdateReferenceCreate(
                            target_update_id=update_ids[update["solves"]],
                            reason=UpdateReferenceReason.SOLVES,
                        )
                    )
                payload = UpdateCreate(
                    title=update["title"],
                    body=update["body"],
                    type=UpdateType(update["type"]),
                    public=True,
                    references=references,
                    media_upload_ids=[media_ids[update["image"]]],
                )
                result = update_service.create_project_update(
                    project.id, owner_ids[data["author"]], payload
                )
                row = session.get(Update, result.id)
                if row is None:
                    raise RuntimeError("The update service returned a missing update.")
                row.created_at = now - timedelta(days=update["days_ago"])
                row.updated_at = row.created_at
                update_ids[update["slug"]] = row.id
                created_updates.append(row)

            created_at = min(item.created_at for item in created_updates) - timedelta(
                days=7
            )
            project.created_at = created_at
            project.published_at = created_at
            if project.status == ProjectStatus.COMPLETED:
                project.completed_at = max(item.created_at for item in created_updates)
            for resource in data["resources"]:
                resource_service.create(
                    project.id,
                    owner_ids[data["author"]],
                    ResourceCreate(
                        upload_id=media_ids[f"{data['slug']}:{resource['filename']}"],
                        title=resource["title"],
                        description=resource["description"],
                    ),
                )
            created_projects.append((project, data["discussion_terms"], data["author"]))

        for index, data in enumerate(GENERATED_PROJECTS):
            title, category, related_area, detail, problem, solution, tags = data
            category_id = categories.get(category)
            if category_id is None:
                raise ValueError(f"Missing generated-project category {category!r}.")
            author = (
                "demo_maker"
                if index == 0
                else rng.choice(
                    [
                        username
                        for username in owner_ids
                        if username not in {"demo_newuser"}
                    ]
                )
            )
            summary = (
                f"A practical {detail} build, documented from the first prototype "
                "through a tested revision."
            )
            created = project_service.create_project(
                owner_ids[author],
                ProjectCreate(
                    title=title,
                    summary=summary,
                    description=(
                        f"This community project is a small, repairable build about "
                        f"{detail} and {related_area}. The notes include the "
                        "first test, what failed, "
                        "and the revision that made it more useful."
                    ),
                    category_id=category_id,
                    tags=list(tags),
                ),
            )
            project_service.publish_project(created.id, owner_ids[author])
            if index % 3 == 0:
                project_service.update_status(
                    created.id,
                    owner_ids[author],
                    ProjectStatusUpdate(status=ProjectStatus.COMPLETED),
                )
            update_ids = {}
            created_updates = []
            project_template = {
                "detail": detail,
                "summary": summary,
                "issue": problem,
                "solution": solution,
            }
            for update in _generated_update_payloads(project_template):
                references = []
                if update.get("solves"):
                    references.append(
                        UpdateReferenceCreate(
                            target_update_id=update_ids[update["solves"]],
                            reason=UpdateReferenceReason.SOLVES,
                        )
                    )
                update_result = update_service.create_project_update(
                    created.id,
                    owner_ids[author],
                    UpdateCreate(
                        title=update["title"],
                        body=update["body"],
                        type=update["type"],
                        public=True,
                        references=references,
                    ),
                )
                row = session.get(Update, update_result.id)
                if row is None:
                    raise RuntimeError("The update service returned a missing update.")
                row.created_at = now - timedelta(days=update["days_ago"] - index % 9)
                row.updated_at = row.created_at
                update_ids[update["slug"]] = row.id
                created_updates.append(row)
            created.created_at = now - timedelta(days=82 + index % 80)
            created.published_at = created.created_at
            if created.status == ProjectStatus.COMPLETED:
                created.completed_at = max(item.created_at for item in created_updates)
            terms = [detail, related_area, tags[0], tags[-1], category.lower()]
            created_projects.append((created, terms, author))

        for project, terms, owner in created_projects:
            comment_count = rng.randint(5, 8)
            selected = rng.sample(range(len(COMMENT_TEMPLATES)), comment_count)
            project_age_days = max(1, (now - project.created_at).days)
            for position, template_index in enumerate(selected):
                detail = terms[position % len(terms)]
                text = COMMENT_TEMPLATES[template_index].format(
                    detail=detail, title=project.title
                )
                commenter = rng.choice(
                    [username for username in owner_ids if username != "demo_newuser"]
                )
                row = comments_service.create_comment(
                    project.id, owner_ids[commenter], text
                )
                comment = row[0]
                comment.created_at = now - timedelta(
                    days=min(
                        project_age_days - 1,
                        max(0, min(180, int(rng.expovariate(1 / 48)))),
                    )
                )
                if position % 3 == 0 and commenter != owner:
                    reply = comments_service.create_comment(
                        project.id,
                        owner_ids[owner],
                        OWNER_REPLIES[position % len(OWNER_REPLIES)].format(
                            detail=detail
                        ),
                    )
                    reply_comment = reply[0]
                    reply_comment.parent_id = comment.id
                    reply_comment.created_at = min(
                        now,
                        comment.created_at + timedelta(hours=rng.randint(2, 36)),
                    )

        eligible = [username for username in owner_ids if username != "demo_newuser"]
        popular = {
            "demo_maker": 28,
            "nadiya_chen": 23,
            "marcus_reed": 19,
            "elena_vasquez": 16,
        }
        for creator in eligible:
            target_count = popular.get(creator, rng.randint(2, 7))
            followers = rng.sample(
                [username for username in eligible if username != creator],
                target_count,
            )
            for follower in followers:
                session.add(
                    CreatorFollow(
                        follower_id=owner_ids[follower],
                        followed_id=owner_ids[creator],
                        followed_at=now
                        - timedelta(
                            days=max(0, min(180, int(rng.expovariate(1 / 55))))
                        ),
                        notifications_enabled=False,
                    )
                )
        session.flush()
        return len(created_projects), len(COMMENT_TEMPLATES), len(eligible)


# pylint: disable=too-many-locals
def seed_demo_data(
    session_factory,
    projects: list[dict[str, Any]],
    *,
    target: str,
) -> None:
    from app.accounts.users.models import User
    from app.media.models import FileAsset
    from app.media.service import ObjectStorage
    from app.projects.project.models import Project
    from app.social.models import CreatorFollow
    from sqlalchemy import func, select

    if _already_seeded(session_factory):
        return
    now = datetime.now(timezone.utc)
    storage = ObjectStorage()
    try:
        _create_users(session_factory, storage, target, now)
        media_ids = _upload_hero_assets(session_factory, storage)
        projects_created, _, _ = _seed_rows(
            session_factory, projects, media_ids, now, storage
        )
        with session_factory() as session:
            users_count = (
                session.scalar(
                    select(func.count())
                    .select_from(User)
                    .where(User.email.like(f"%@{DEMO_DOMAIN}"))
                )
                or 0
            )
            project_count = (
                session.scalar(
                    select(func.count())
                    .select_from(Project)
                    .where(
                        Project.author_id.in_(
                            select(User.id).where(User.email.like(f"%@{DEMO_DOMAIN}"))
                        )
                    )
                )
                or 0
            )
            from app.feed_items.comments.models import Comment

            demo_ids = select(User.id).where(User.email.like(f"%@{DEMO_DOMAIN}"))
            comment_count = (
                session.scalar(
                    select(func.count())
                    .select_from(Comment)
                    .where(Comment.author_id.in_(demo_ids))
                )
                or 0
            )
            follow_count = (
                session.scalar(
                    select(func.count())
                    .select_from(CreatorFollow)
                    .where(CreatorFollow.follower_id.in_(demo_ids))
                )
                or 0
            )
            asset_count = (
                session.scalar(
                    select(func.count())
                    .select_from(FileAsset)
                    .where(FileAsset.owner_id.in_(demo_ids))
                )
                or 0
            )
        if (
            users_count != EXPECTED_USER_COUNT
            or projects_created != EXPECTED_PROJECT_COUNT
        ):
            raise RuntimeError(
                f"Unexpected seed totals: {users_count} users, "
                f"{projects_created} projects."
            )
        print(
            f"Seed totals: {users_count} users, {project_count} projects, "
            f"{comment_count} comments/replies, {follow_count} follows, "
            f"{asset_count} uploaded file assets."
        )
    # Cleanup runs for any failed operation; preserve the original error.
    except Exception:  # pylint: disable=broad-exception-caught
        try:
            cleanup_demo_data(session_factory, storage)
        except Exception:  # pylint: disable=broad-exception-caught
            logger.exception("Could not fully clean up after the seed failed.")
        raise


# pylint: disable=too-many-locals
def cleanup_demo_data(
    session_factory,
    storage,
) -> int:
    """Delete R2 objects first, then ORM rows belonging to demo-domain users."""

    from app.accounts.users.models import Profile, User
    from app.feed_items.comments.models import Comment
    from app.feed_items.feed_item.models import FeedItem
    from app.media.models import FileAsset
    from app.media.service import stored_locations
    from sqlalchemy import delete, select

    with session_factory() as session:
        users = list(
            session.scalars(
                select(User).where(User.email.like(f"%@{DEMO_DOMAIN}"))
            ).all()
        )
        user_ids = [user.id for user in users]
        profile_keys = (
            list(
                session.scalars(
                    select(Profile.profile_picture_key).where(
                        Profile.user_id.in_(user_ids),
                        Profile.profile_picture_key.is_not(None),
                    )
                ).all()
            )
            if user_ids
            else []
        )
        assets = (
            list(
                session.scalars(
                    select(FileAsset).where(FileAsset.owner_id.in_(user_ids))
                ).all()
            )
            if user_ids
            else []
        )
        locations = [
            location for asset in assets for location in stored_locations(asset)
        ]

    for key in profile_keys:
        storage.delete_object(_public_bucket(), key)
    for location in locations:
        storage.delete_object(location.bucket, location.key)

    if user_ids:
        with session_factory.begin() as session:
            session.execute(delete(Comment).where(Comment.author_id.in_(user_ids)))
            session.execute(delete(FeedItem).where(FeedItem.author_id.in_(user_ids)))
            session.execute(delete(FileAsset).where(FileAsset.owner_id.in_(user_ids)))
            session.execute(delete(User).where(User.id.in_(user_ids)))
    return len(user_ids)


if __name__ == "__main__":
    raise SystemExit(main())
