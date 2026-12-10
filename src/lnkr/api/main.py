"""
Main module for the routes.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

from fastapi import APIRouter, Depends

from lnkr.api.dependencies.rate_limit import limit_api_requests
from lnkr.api.routes import auth_route, click_route, forward_route, health_route, link_route, user_route
from lnkr.config.application_settings import application_settings

api_router = APIRouter(dependencies=[Depends(limit_api_requests)])

api_router.include_router(health_route.router, prefix=application_settings.API_VERSION_PREFIX, tags=["health"])

api_router.include_router(auth_route.router, prefix=application_settings.API_VERSION_PREFIX, tags=["auth"])
api_router.include_router(user_route.router, prefix=application_settings.API_VERSION_PREFIX, tags=["user"])

api_router.include_router(link_route.router, prefix=application_settings.API_VERSION_PREFIX, tags=["link"])
api_router.include_router(click_route.router, prefix=application_settings.API_VERSION_PREFIX, tags=["click"])
api_router.include_router(forward_route.router, prefix=application_settings.API_VERSION_PREFIX, tags=["forward"])
