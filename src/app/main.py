import logging
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

import app.core.logger as _logger
import app.models  # noqa: F401
from app.api.v1 import get_router
from app.core.config import settings
from app.core.db.engine_factory import DatabaseFactory
from app.models.base_model import Base

logger = logging.getLogger(__file__)
logger.info(f"[REST API Handler] Starting - Log level: {settings.log_level}")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    engine = DatabaseFactory.create_engine(settings.database_url_async)
    logger.info('Database connected')
    session_maker = DatabaseFactory.create_session_maker(engine)

    if settings.db_auto_create:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    app.state.db_engine = engine
    app.state.session_maker = session_maker

    yield

    await app.state.db_engine.dispose()
    logger.info('Database disconnected')


def get_app() -> FastAPI:
    app = FastAPI(
        title="Test",
        version="0.1.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(get_router())
    os.makedirs(settings.static_dir, exist_ok=True)
    app.mount("/static", StaticFiles(directory=settings.static_dir), name="static")

    return app


app = get_app()


def main() -> None:
    uvicorn.run(
        "app.main:get_app",
        host=settings.server_host,
        port=settings.server_port,
        reload=settings.server_reload,
        log_level=settings.log_level.value.lower(),
        factory=True,
    )


if __name__ == "__main__":
    main()
