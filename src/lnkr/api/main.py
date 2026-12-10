"""
Main module for the routes.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

from fastapi import APIRouter, Depends

from lnkr.api.dependencies.rate_limit import limit_api_requests
from lnkr.api.routes import auth_route, click_route, forward_route, health_route, link_route, user_route
from lnkr.config.application_settings import application_settings

api_router = APIRouter(prefix=application_settings.API_VERSION_PREFIX)

api_router.include_router(health_route.router, tags=["health"])

limited_router = APIRouter(dependencies=[Depends(limit_api_requests)])

limited_router.include_router(auth_route.router, tags=["auth"])
limited_router.include_router(user_route.router, tags=["user"])

limited_router.include_router(link_route.router, tags=["link"])
limited_router.include_router(click_route.router, tags=["click"])
limited_router.include_router(forward_route.router, tags=["forward"])

api_router.include_router(limited_router)
