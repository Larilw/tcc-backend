import os
from collections.abc import AsyncIterator
from datetime import UTC, datetime

import pytest
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool


class _TestSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    test_database_url: str


# Os testes usam sempre o banco de testes (TEST_DATABASE_URL), nunca o de desenvolvimento.
# Precisa rodar antes de qualquer import de app.*, que lê DATABASE_URL.
os.environ["DATABASE_URL"] = _TestSettings().test_database_url
os.environ["JWT_SECRET"] = "segredo-de-teste-com-mais-de-32-bytes"


@pytest.fixture(scope="session")
def migrated_db() -> None:
    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture
async def connection(migrated_db) -> AsyncIterator[AsyncConnection]:
    """Conexão numa transação desfeita no fim do teste (D-32)."""
    engine = create_async_engine(os.environ["DATABASE_URL"], poolclass=NullPool)
    async with engine.connect() as conn:
        transaction = await conn.begin()
        yield conn
        await transaction.rollback()
    await engine.dispose()


@pytest.fixture
async def session(connection) -> AsyncIterator[AsyncSession]:
    async with open_session(connection) as db_session:
        yield db_session


def open_session(connection: AsyncConnection) -> AsyncSession:
    # O commit do código testado vira savepoint, dentro da transação do teste.
    return AsyncSession(
        connection, expire_on_commit=False, join_transaction_mode="create_savepoint"
    )


class FakeClock:
    """Relógio que o teste adianta para controlar expiração e bloqueio."""

    def __init__(self) -> None:
        self.now = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def api(connection, clock):
    """Aplicação ligada ao banco e ao relógio do teste."""
    from app.clock import get_now
    from app.config import get_settings
    from app.db import get_session
    from app.main import create_app

    async def _session() -> AsyncIterator[AsyncSession]:
        async with open_session(connection) as db_session:
            yield db_session

    application = create_app(get_settings())
    application.dependency_overrides[get_session] = _session
    application.dependency_overrides[get_now] = lambda: clock.now
    return application


@pytest.fixture
async def client(api) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(
        transport=ASGITransport(api), base_url="http://test"
    ) as http_client:
        yield http_client
