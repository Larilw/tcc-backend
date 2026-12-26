from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.router import router as auth_router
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
    api_router = APIRouter(prefix=API_PREFIX)
    api_router.include_router(auth_router)
    application.include_router(api_router)
    return application


app = create_app(get_settings())
