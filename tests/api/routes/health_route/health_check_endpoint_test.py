"""
Tests for the health check endpoint.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

import logging
from typing import TYPE_CHECKING
from unittest import mock

from fastapi import status
from redis.exceptions import RedisError
from sqlalchemy.exc import OperationalError

from lnkr.config.application_settings import ApplicationEnvironment, application_settings

if TYPE_CHECKING:
    import pytest
    from httpx2 import AsyncClient
    from redis.asyncio import Redis
    from sqlalchemy.ext.asyncio import AsyncSession


async def test_health_check__database_failure(
    client: AsyncClient,
    session: AsyncSession,
    caplog: pytest.LogCaptureFixture,
) -> None:
    database_error = OperationalError("SELECT 1", None, OSError("database unavailable"))

    with mock.patch.object(session, "execute", mock.AsyncMock(side_effect=database_error)):
        response = await client.get(url="/health")

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE

    data = response.json()

    assert data == {"message": "Database connection failed"}
    records = [
        record
        for record in caplog.records
        if record.name == "lnkr.api.routes.health_route" and record.getMessage() == "Database health check failed"
    ]
    assert records
    assert records[0].levelno == logging.ERROR
    assert records[0].exc_info
    assert records[0].exc_info[1] is database_error


async def test_health_check__redis_ping_exception(
    client: AsyncClient, cache: Redis, caplog: pytest.LogCaptureFixture
) -> None:
    cache_error = RedisError("cache unavailable")

    with mock.patch.object(cache, "ping", mock.AsyncMock(side_effect=cache_error)):
        response = await client.get(url="/health")

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE

    data = response.json()

    assert data == {"message": "Cache connection failed"}
    records = [
        record
        for record in caplog.records
        if record.name == "lnkr.api.routes.health_route" and record.getMessage() == "Cache health check failed"
    ]
    assert records
    assert records[0].levelno == logging.ERROR
    assert records[0].exc_info
    assert records[0].exc_info[1] is cache_error


async def test_health_check__redis_ping_false(
    client: AsyncClient, cache: Redis, caplog: pytest.LogCaptureFixture
) -> None:
    with mock.patch.object(cache, "ping", mock.AsyncMock(return_value=False)):
        response = await client.get(url="/health")

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE

    data = response.json()

    assert data == {"message": "Cache connection failed"}
    assert ("lnkr.api.routes.health_route", logging.ERROR, "Cache health check returned false") in caplog.record_tuples


async def test_health_check__healthy_dependencies(client: AsyncClient) -> None:
    with mock.patch.object(application_settings, "APPLICATION_IMAGE_VERSION", "sha-1234567"):
        response = await client.get(url="/health")

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert data == {
        "message": "lnkr api running",
        "environment": ApplicationEnvironment.DEVELOPMENT,
        "version": "sha-1234567",
        "database": True,
        "cache": True,
    }
