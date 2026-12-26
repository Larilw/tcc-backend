from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import service
from app.auth.dependencies import CurrentUser
from app.auth.schemas import CurrentUserOut, LoginRequest, TokenPair
from app.clock import get_now
from app.config import Settings, get_settings
from app.db import get_session
from app.errors import ErrorResponse
from app.models import User

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post(
    "/login",
    summary="Login",
    responses={
        401: {"model": ErrorResponse, "description": "E-mail ou senha inválidos"},
        429: {"model": ErrorResponse, "description": "E-mail bloqueado por tentativas"},
    },
)
async def login(
    credentials: LoginRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    now: Annotated[datetime, Depends(get_now)],
) -> TokenPair:
    try:
        return await service.login(session, settings, now, credentials)
    except service.InvalidCredentialsError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "E-mail ou senha inválidos"
        ) from None
    except service.LoginBlockedError:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS, "Muitas tentativas, tente mais tarde"
        ) from None


@router.get(
    "/me",
    summary="Usuário atual",
    response_model=CurrentUserOut,
    responses={401: {"model": ErrorResponse, "description": "Não autenticado"}},
)
async def read_current_user(user: CurrentUser) -> User:
    return user
