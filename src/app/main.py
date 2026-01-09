import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

import app.core.logger as _logger
from app.core.config import settings
from app.core.db.engine_factory import DatabaseFactory

logger = logging.getLogger(__file__)
logger.info(f"[REST API Handler] Starting - Log level: {settings.log_level}")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    engine = DatabaseFactory.create_engine(settings.database_url_async)
    logger.info('Database connected')
    session_maker = DatabaseFactory.create_session_maker(engine)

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
