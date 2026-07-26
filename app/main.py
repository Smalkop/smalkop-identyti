from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import os
import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.core.rate_limit import limiter
from app.db.engine import async_session_factory, engine
from app.db.seed import seed_roles_and_permissions
from app.routers import audit, auth, internal, roles, sessions, users

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    async with async_session_factory() as session:
        await seed_roles_and_permissions(session)
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS.split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.exception("unhandled_exception", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Error interno del servidor"},
        )

    app.include_router(audit.router)
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(roles.router)
    app.include_router(sessions.router)
    app.include_router(internal.router)

    @app.get("/health")
    async def health():
        return {"status": "ok", "service": settings.APP_NAME}

    static_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
    if os.path.isdir(static_dir):
        app.mount(
            "/assets",
            StaticFiles(directory=os.path.join(static_dir, "assets")),
            name="static_assets",
        )

        @app.get("/{full_path:path}", include_in_schema=False)
        async def serve_spa(full_path: str):
            if not full_path or not full_path.startswith(("auth/", "users", "roles", "sessions", "audit", "internal/", "docs", "redoc", "openapi.json")):
                if not full_path or full_path == "health":
                    return FileResponse(os.path.join(static_dir, "index.html"))
                filepath = os.path.join(static_dir, full_path)
                if os.path.isfile(filepath):
                    return FileResponse(filepath)
                return FileResponse(os.path.join(static_dir, "index.html"))
            return JSONResponse(status_code=404, content={"detail": "Not found"})

    return app


app = create_app()
