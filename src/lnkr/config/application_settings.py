"""
Application configurations.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

from enum import StrEnum

from pydantic import SecretStr  # noqa: TC002
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApplicationEnvironment(StrEnum):
    """Environment enumeration."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class ApplicationSettings(BaseSettings):
    """Application configurations."""

    # TODO: Use `secrets_dir="/run/secrets"` for docker secrets in production.
    model_config = SettingsConfigDict(case_sensitive=True)

    # General
    ENVIRONMENT: ApplicationEnvironment
    APPLICATION_IMAGE_VERSION: str = "development"
    FRONTEND_APP_URL: str
    FRONTEND_FORWARD_URL: str
    DEVELOPMENT_USER_EMAIL: str = "user@example.com"

    LOGIN_TOKEN_EXPIRE_MINUTES: int = 10
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ACCESS_TOKEN_SECRET_KEY: SecretStr
    ACCESS_TOKEN_ALGORITHM: str = "HS256"  # noqa: S105

    FRONTEND_API_KEY: SecretStr

    LINK_CACHE_TTL_SECONDS: int = 60  # 1 minute

    SENTRY_DSN: SecretStr | None = None

    # User
    USER_LINK_LIMIT: int = 100

    # API
    API_VERSION: str = "v1"

    AUTH_PREFIX: str = "/auth"
    USER_PREFIX: str = "/user"

    LINKS_PREFIX: str = "/links"
    FORWARD_PREFIX: str = "/forward"

    @property
    def API_VERSION_PREFIX(self) -> str:  # noqa: N802
        """Return the path prefix for the configured API version."""
        return f"/{self.API_VERSION}"

    # Redis
    REDIS_HOST: str
    REDIS_PORT: int = 6379
    REDIS_USERNAME: str
    REDIS_PASSWORD: SecretStr
    REDIS_DATABASE_APPLICATION: int = 0

    # SMTP
    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USER: str
    SMTP_PASSWORD: SecretStr
    FROM_EMAIL: str

    # GeoIP
    GEOIP_COUNTRY_DATABASE_PATH: str = "geoip/GeoLite2-Country.mmdb"


application_settings = ApplicationSettings()
