"""
Rate limits for API operations.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

import ipaddress
import logging
from typing import TYPE_CHECKING, Annotated

from fastapi import Depends, Header, Request
from pyrate_limiter import Duration, Rate
from redis.exceptions import RedisError

from lnkr.api.dependencies.cache import get_cache
from lnkr.api.dependencies.header import CLIENT_IP_HEADER, check_frontend_api_key
from lnkr.cache.rate_limit_cache import consume_rate_limit
from lnkr.exceptions import RateLimitExceededError
from lnkr.models import LoginTokenCreate  # noqa: TC001

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from redis.asyncio import Redis

logger = logging.getLogger(__name__)


def get_rate_limit_client(
    request: Request,
    frontend_authenticated: Annotated[bool, Depends(check_frontend_api_key)],
    x_client_ip: Annotated[
        str | None,
        Header(alias=CLIENT_IP_HEADER, description="Optional visitor IP, trusted only with a valid frontend API key."),
    ] = None,
) -> str:
    """Use authenticated visitor IPs when supplied, otherwise the proxy-resolved peer."""
    address = _parse_ip_address(x_client_ip) if frontend_authenticated else None
    if address is None:
        address = _parse_ip_address(request.client.host if request.client is not None else None)
    if address is None:
        # Missing or malformed peer identities share a bucket to prevent bypassing limits.
        return "unknown"
    return _normalize_client(address)


def _parse_ip_address(value: str | None) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    if value is None:
        return None
    try:
        return ipaddress.ip_address(value.strip())
    except ValueError:
        return None


def _normalize_client(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> str:
    if isinstance(address, ipaddress.IPv4Address):
        return str(address)
    if address.ipv4_mapped is not None:
        return str(address.ipv4_mapped)
    # IPv6 clients can rotate addresses within their assigned subnet.
    return str(ipaddress.ip_network(f"{address}/64", strict=False))


async def _enforce_limits(cache: Redis, scope: str, identity: str, rates: list[Rate]) -> None:
    """Enforce available limits, logging Redis failures and allowing requests through."""
    try:
        allowed = await consume_rate_limit(cache, scope, identity, rates)
    except RedisError:
        logger.warning("Rate limit check for scope %r failed, allowing request", scope, exc_info=True)
        return

    if not allowed:
        raise RateLimitExceededError


def _limit_client(scope: str, rates: list[Rate]) -> Callable[[Redis, str], Awaitable[None]]:
    """Create a dependency that limits requests per client within the given scope."""

    async def limit(
        cache: Annotated[Redis, Depends(get_cache)],
        client: Annotated[str, Depends(get_rate_limit_client)],
    ) -> None:
        await _enforce_limits(cache, scope, client, rates)

    return limit


async def limit_api_requests(
    cache: Annotated[Redis, Depends(get_cache)],
    frontend_authenticated: Annotated[bool, Depends(check_frontend_api_key)],
    client: Annotated[str, Depends(get_rate_limit_client)],
) -> None:
    """Limit requests per client, allowing more for frontend requests than for direct API calls."""
    if frontend_authenticated:
        await _enforce_limits(cache, "general-frontend", client, [Rate(120, Duration.MINUTE, burst=240)])
    else:
        await _enforce_limits(cache, "general-direct", client, [Rate(20, Duration.MINUTE), Rate(300, Duration.HOUR)])


limit_verify_login_token = _limit_client("verify-login-token", [Rate(10, Duration.MINUTE), Rate(20, Duration.HOUR)])
limit_refresh_auth_tokens = _limit_client("refresh-auth-tokens", [Rate(15, Duration.MINUTE)])
limit_unlock_target_url = _limit_client(
    "unlock-target-url",
    [Rate(60, Duration.HOUR, burst=10), Rate(200, Duration.DAY)],
)


async def limit_request_login_token(
    cache: Annotated[Redis, Depends(get_cache)],
    client: Annotated[str, Depends(get_rate_limit_client)],
    login_token_create: LoginTokenCreate,
) -> None:
    """Limit login token requests per client and per email address across all clients."""
    await _enforce_limits(cache, "request-login-token", client, [Rate(5, Duration.MINUTE), Rate(50, Duration.DAY)])
    await _enforce_limits(
        cache,
        "send-login-token-email",
        login_token_create.email.casefold(),
        [Rate(3, Duration.MINUTE * 15), Rate(10, Duration.DAY)],
    )
