import asyncio

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import get_settings


async def _current_revision() -> str:
    engine = create_async_engine(get_settings().database_url)
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT version_num FROM alembic_version"))
        revision = result.scalar_one()
    await engine.dispose()
    return revision


def test_upgrade_head_applies_all_migrations():
    config = Config("alembic.ini")

    command.upgrade(config, "head")

    head = ScriptDirectory.from_config(config).get_current_head()
    assert asyncio.run(_current_revision()) == head
