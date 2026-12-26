from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Role, User
from app.security import hash_password

EMAIL = "ana@exemplo.com"
PASSWORD = "segredo123"
PASSWORD_HASH = hash_password(PASSWORD)


async def create_user(session: AsyncSession, **fields) -> User:
    defaults = {
        "name": "Ana",
        "email": EMAIL,
        "password_hash": PASSWORD_HASH,
        "role": Role.MANAGER,
        "active": True,
    }
    user = User(**(defaults | fields))
    session.add(user)
    await session.commit()
    return user
