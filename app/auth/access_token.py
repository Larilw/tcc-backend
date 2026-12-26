from datetime import datetime

import jwt

_ALGORITHM = "HS256"


def create_access_token(
    user_id: int, role: str, expires_at: datetime, secret: str
) -> str:
    claims = {"sub": str(user_id), "role": role, "exp": expires_at}
    return jwt.encode(claims, secret, algorithm=_ALGORITHM)


def read_user_id(token: str, secret: str, now: datetime) -> int | None:
    """Devolve o id do usuário, ou None se o token for inválido ou expirado (D-12)."""
    try:
        claims = jwt.decode(
            token,
            secret,
            algorithms=[_ALGORITHM],
            # O exp é conferido abaixo com o relógio da aplicação, que os testes controlam.
            options={"require": ["sub", "exp"], "verify_exp": False},
        )
    except jwt.InvalidTokenError:
        return None
    if claims["exp"] <= now.timestamp():
        return None
    return int(claims["sub"])
