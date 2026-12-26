from sqlalchemy import text

from app.db import get_session


async def test_session_connects_to_postgis():
    async for session in get_session():
        result = await session.execute(text("SELECT postgis_version()"))

        assert result.scalar()
