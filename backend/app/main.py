from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine

from app.api.v1.router import router
from app.core.config import Settings
from app.core.errors import register_handlers


def create_app(settings: Settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine = create_engine(
            settings.database_url.get_secret_value(),
            pool_pre_ping=True,
            hide_parameters=True,
        )
        app.state.engine = engine
        try:
            yield
        finally:
            engine.dispose()

    application = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
    application.state.settings = settings
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins.split(","),
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    register_handlers(application)
    application.include_router(router, prefix="/api/v1")
    return application


app = create_app(Settings())
