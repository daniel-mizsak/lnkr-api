"""
Main application.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

import logging
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

import geoip2.database
import redis.asyncio as redis
import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from maxminddb import InvalidDatabaseError
from sentry_sdk.integrations.logging import LoggingIntegration

from lnkr.api.exception_handlers import register_exception_handlers
from lnkr.api.main import api_router
from lnkr.config.application_settings import ApplicationEnvironment, application_settings
from lnkr.database import engine
from lnkr.database.initial_data import create_initial_data
from lnkr.logging_config import configure_logging

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator

logger = logging.getLogger(__name__)

if (application_settings.SENTRY_DSN is not None) and (
    application_settings.ENVIRONMENT != ApplicationEnvironment.DEVELOPMENT
):
    sentry_sdk.init(
        dsn=application_settings.SENTRY_DSN.get_secret_value(),
        environment=application_settings.ENVIRONMENT,
        release=application_settings.APPLICATION_IMAGE_VERSION,
        # https://docs.sentry.io/platforms/python/configuration/options/#data_collection
        data_collection={
            "user_info": False,
            "http_headers": {"request": {"mode": "off"}},
            "cookies": {"mode": "off"},
            "url_query_params": {"mode": "off"},
            "http_bodies": [],
            "stack_frame_variables": False,
            "frame_context_lines": 0,
        },
        max_breadcrumbs=0,
        attach_stacktrace=False,
        integrations=[LoggingIntegration(level=None, event_level=logging.ERROR)],
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """Execute before application startup."""
    configure_logging()
    await create_initial_data()

    # TODO: Avoid interpolating Redis credentials into the URL.
    app.state.cache = redis.from_url(
        "redis://"
        f"{application_settings.REDIS_USERNAME}:"
        f"{application_settings.REDIS_PASSWORD.get_secret_value()}@"
        f"{application_settings.REDIS_HOST}:{application_settings.REDIS_PORT}/"
        f"{application_settings.REDIS_DATABASE_APPLICATION}",
        decode_responses=True,
    )
    try:
        app.state.geoip_reader = geoip2.database.Reader(application_settings.GEOIP_COUNTRY_DATABASE_PATH)
    except OSError, InvalidDatabaseError:
        app.state.geoip_reader = None
        logger.warning("GeoIP database is unavailable", exc_info=True)

    yield

    if app.state.geoip_reader is not None:
        app.state.geoip_reader.close()
    await app.state.cache.close()
    await engine.dispose()


app = FastAPI(
    title="lnkr",
    description="Link manager REST API.",
    version=application_settings.API_VERSION,
    lifespan=lifespan,
    swagger_ui_parameters={
        "defaultModelsExpandDepth": 0,
        "displayRequestDuration": True,
    },
)


register_exception_handlers(app)


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    """Redirect to API documentation."""
    return RedirectResponse(url="/docs")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"]
    if application_settings.ENVIRONMENT == ApplicationEnvironment.DEVELOPMENT
    else [application_settings.FRONTEND_APP_URL, application_settings.FRONTEND_FORWARD_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(api_router)
