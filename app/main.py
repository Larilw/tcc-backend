from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings

API_PREFIX = "/api/v1"


def create_app(settings: Settings) -> FastAPI:
    application = FastAPI(title="tcc-backend")
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(APIRouter(prefix=API_PREFIX))
    return application


app = create_app(get_settings())
