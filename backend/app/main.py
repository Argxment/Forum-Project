from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import router
from app.core.config import Settings
from app.core.errors import register_handlers


def create_app(settings: Settings) -> FastAPI:
    application = FastAPI(title=settings.app_name, version="1.0.0")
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
