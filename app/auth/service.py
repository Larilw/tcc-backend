import asyncio
from datetime import datetime, timedelta
from functools import lru_cache

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.access_token import create_access_token
from app.auth.lockout import LockoutPolicy
from app.auth.schemas import LoginRequest, TokenPair
from app.config import Settings
from app.models import LoginAttempt, RefreshToken, User
from app.security import generate_token, hash_password, hash_token, verify_password


class InvalidCredentialsError(Exception):
    """E-mail inexistente, senha errada ou usuário inativo (D-08)."""


class LoginBlockedError(Exception):
    """E-mail bloqueado por tentativas (RN-17)."""


async def login(
    session: AsyncSession, settings: Settings, now: datetime, credentials: LoginRequest
) -> TokenPair:
    await _lock_email(session, credentials.email)
    if await _is_blocked(session, settings, now, credentials.email):
        raise LoginBlockedError
    user = await _authenticate(session, credentials)
    if user is None:
        session.add(LoginAttempt(email=credentials.email, attempted_at=now))
        await session.commit()
        raise InvalidCredentialsError
    await session.execute(
        delete(LoginAttempt).where(LoginAttempt.email == credentials.email)
    )
    tokens = _issue_tokens(session, settings, now, user)
    await session.commit()
    return tokens


async def _lock_email(session: AsyncSession, email: str) -> None:
    # Logins simultâneos do mesmo e-mail esperam a vez, para não passarem do limite de falhas.
    await session.execute(
        select(func.pg_advisory_xact_lock(func.hashtextextended(email, 0)))
    )


async def _is_blocked(
    session: AsyncSession, settings: Settings, now: datetime, email: str
) -> bool:
    policy = LockoutPolicy(
        max_failures=settings.login_max_failures,
        window=timedelta(minutes=settings.login_window_minutes),
        duration=timedelta(minutes=settings.login_lock_minutes),
    )
    expired_before = now - policy.window - policy.duration
    await session.execute(
        delete(LoginAttempt).where(
            LoginAttempt.email == email, LoginAttempt.attempted_at < expired_before
        )
    )
    failures = await session.scalars(
        select(LoginAttempt.attempted_at).where(LoginAttempt.email == email)
    )
    return policy.is_blocked(failures.all(), now)


async def _authenticate(
    session: AsyncSession, credentials: LoginRequest
) -> User | None:
    user = await session.scalar(select(User).where(User.email == credentials.email))
    # Sem conta, confere um hash qualquer: o tempo de resposta não revela se ela existe (RN-17).
    password_hash = user.password_hash if user else _unknown_user_hash()
    matches = await asyncio.to_thread(
        verify_password, credentials.password, password_hash
    )
    return user if user and matches and user.active else None


@lru_cache
def _unknown_user_hash() -> str:
    return hash_password(generate_token())


def _issue_tokens(
    session: AsyncSession, settings: Settings, now: datetime, user: User
) -> TokenPair:
    refresh_token = generate_token()
    session.add(
        RefreshToken(
            app_user_id=user.id,
            token_hash=hash_token(refresh_token),
            expires_at=now + timedelta(days=settings.refresh_token_days),
        )
    )
    access_expires_at = now + timedelta(minutes=settings.access_token_minutes)
    access_token = create_access_token(
        user.id, user.role, access_expires_at, settings.jwt_secret
    )
    return TokenPair(access_token=access_token, refresh_token=refresh_token)
