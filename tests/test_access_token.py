from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.auth.access_token import create_access_token, read_user_id

SECRET = "um-segredo-qualquer-com-mais-de-32-bytes"
NOW = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)


def _token() -> str:
    return create_access_token(7, "manager", NOW + timedelta(minutes=15), SECRET)


def test_access_token_carries_user_role_and_expiration():
    claims = jwt.decode(
        _token(), SECRET, algorithms=["HS256"], options={"verify_exp": False}
    )

    assert claims == {"sub": "7", "role": "manager", "exp": 1768047300}


def test_valid_access_token_returns_user_id():
    assert read_user_id(_token(), SECRET, NOW + timedelta(minutes=14, seconds=59)) == 7


def test_expired_access_token_is_refused():
    assert read_user_id(_token(), SECRET, NOW + timedelta(minutes=15)) is None


@pytest.mark.parametrize(
    "token",
    [
        jwt.encode({"sub": "7", "exp": 1768047300}, "x" * 40, algorithm="HS256"),
        jwt.encode({"sub": "7", "exp": 1768047300}, None, algorithm="none"),
        jwt.encode({"sub": "7"}, SECRET, algorithm="HS256"),
        jwt.encode({"exp": 1768047300}, SECRET, algorithm="HS256"),
        "não é um jwt",
    ],
    ids=["assinatura errada", "sem assinatura", "sem exp", "sem sub", "malformado"],
)
def test_invalid_access_token_is_refused(token):
    assert read_user_id(token, SECRET, NOW) is None
