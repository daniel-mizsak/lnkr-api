"""
Tests for application settings.

These tests verify application defaults and local development configuration.
API tests reference these values, so explicit assertions catch accidental changes.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

from lnkr.config.application_settings import ApplicationEnvironment, application_settings


def test_application_environment__supported_values() -> None:
    assert set(ApplicationEnvironment.__members__.keys()) == {"DEVELOPMENT", "STAGING", "PRODUCTION"}

    assert ApplicationEnvironment.DEVELOPMENT.value == "development"
    assert ApplicationEnvironment.STAGING.value == "staging"
    assert ApplicationEnvironment.PRODUCTION.value == "production"


def test_application_settings__configured_values() -> None:
    # General
    assert application_settings.ENVIRONMENT == ApplicationEnvironment.DEVELOPMENT
    assert application_settings.APPLICATION_IMAGE_VERSION == "development"
    assert application_settings.FRONTEND_APP_URL == "http://localhost:3000"
    assert application_settings.FRONTEND_FORWARD_URL == "http://localhost:3001"
    assert application_settings.DEVELOPMENT_USER_EMAIL == "user@example.com"

    assert application_settings.LOGIN_TOKEN_EXPIRE_MINUTES == 10
    assert application_settings.REFRESH_TOKEN_EXPIRE_DAYS == 7
    assert application_settings.ACCESS_TOKEN_EXPIRE_MINUTES == 30
    assert application_settings.ACCESS_TOKEN_ALGORITHM == "HS256"  # noqa: S105

    assert application_settings.LINK_CACHE_TTL_SECONDS == 60  # 1 minute

    # User
    assert application_settings.USER_LINK_LIMIT == 100

    # API
    assert application_settings.API_VERSION == "v1"
    assert application_settings.API_VERSION_PREFIX == "/v1"

    assert application_settings.AUTH_PREFIX == "/auth"
    assert application_settings.USER_PREFIX == "/user"

    assert application_settings.LINKS_PREFIX == "/links"
    assert application_settings.FORWARD_PREFIX == "/forward"

    # SMTP
    assert application_settings.FROM_EMAIL == "hello@example.com"
