# AI declaration: Below 50% AI-generated
"""FastAPI application entrypoint and health-check routes."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import text

from app.accounts.auth.router import router as auth_router
from app.accounts.users.router import router as users_router
from app.core.config import settings
from app.core.database import SessionLocal, engine
from app.discovery.explore.router import router as explore_router
from app.discovery.feed.router import router as discovery_feed_router
from app.feed_items.comments.router import router as comments_router
from app.knowledge.router import router as knowledge_router
from app.media.local_storage_router import router as local_storage_router
from app.media.processing import fail_interrupted_processing
from app.media.router import router as media_router
from app.media.dependencies import get_object_storage
from app.moderation.router import router as moderation_router
from app.notifications.router import router as notifications_router
from app.projects.project.router import router as project_router
from app.projects.resources.router import router as resources_router
from app.projects.tutorials.router import router as tutorials_router
from app.projects.updates.media.router import router as update_media_router
from app.projects.updates.router import router as updates_router
from app.social.router import public_router as social_public_router
from app.social.router import router as social_router

_logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    try:
        failed = await run_in_threadpool(
            fail_interrupted_processing, SessionLocal, get_object_storage
        )
        if failed:
            _logger.warning("Failed %d uploads interrupted by a restart", failed)
    # Never stop the API from starting: at worst those uploads stay PROCESSING.
    except Exception:  # pylint: disable=broad-exception-caught
        _logger.exception("Could not check for interrupted uploads")
    yield


app = FastAPI(
    title="WAYWO API",
    description="Backend API for WAYWO",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(users_router)
app.include_router(auth_router)
app.include_router(media_router)
app.include_router(comments_router)
app.include_router(project_router, prefix="/projects")
app.include_router(updates_router, prefix="/projects")
app.include_router(update_media_router, prefix="/projects")
app.include_router(tutorials_router, prefix="/projects")
app.include_router(resources_router, prefix="/projects")
app.include_router(social_router)
app.include_router(social_public_router)
app.include_router(knowledge_router)
app.include_router(moderation_router)
app.include_router(explore_router, tags=["discovery"])
app.include_router(discovery_feed_router, tags=["discovery"])
app.include_router(notifications_router)

if settings.storage_backend == "local":
    app.include_router(local_storage_router)


@app.get("/")
def root():
    return {"message": "WAYWO backend is running!"}


@app.get("/database-test")
def database_test():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        return {"database": result.scalar()}
