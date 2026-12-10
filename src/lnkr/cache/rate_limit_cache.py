"""
Low level cache operations for rate limiting.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

import hashlib
from typing import TYPE_CHECKING

from pyrate_limiter import Limiter, RedisStateStore, SingleBucketFactory, StateBucket, TokenBucket

if TYPE_CHECKING:
    from pyrate_limiter import Rate
    from redis.asyncio import Redis


async def consume_rate_limit(cache: Redis, scope: str, identity: str, rates: list[Rate]) -> bool:
    """Consume a rate limit token for the given scope and identity."""
    identity_hash = hashlib.sha256(identity.encode()).hexdigest()
    store = RedisStateStore(cache, f"rate-limit:{scope}:{identity_hash}")
    bucket = StateBucket(rates, algorithm=TokenBucket(), store=store)

    factory = SingleBucketFactory(bucket, schedule_leak=False)
    with Limiter(factory) as limiter:
        return await limiter.try_acquire_async(identity_hash, weight=1, blocking=False)
