from datetime import timedelta

import jwt
import pytest
from sqlalchemy import delete

from app.models import RefreshToken
from tests.factories import EMAIL, PASSWORD, create_user

ME = "/api/v1/auth/me"


async def _login(client) -> str:
    response = await client.post(
        "/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD}
    )
    return response.json()["access_token"]


async def _get_me(client, token: str):
    return await client.get(ME, headers={"Authorization": f"Bearer {token}"})


async def test_me_returns_logged_in_user(client, session):
    user = await create_user(session)

    response = await _get_me(client, await _login(client))

    assert response.status_code == 200
    assert response.json() == {
        "id": user.id,
        "name": "Ana",
        "email": EMAIL,
        "role": "manager",
    }


def _assert_not_authenticated(response) -> None:
    assert response.status_code == 401
    assert response.json() == {"detail": "Não autenticado"}
    assert response.headers["WWW-Authenticate"] == "Bearer"


async def test_me_refuses_user_deactivated_after_login(client, session):
    user = await create_user(session)
    token = await _login(client)
    user.active = False
    await session.commit()

    _assert_not_authenticated(await _get_me(client, token))


async def test_me_refuses_token_of_missing_user(client, session):
    user = await create_user(session)
    token = await _login(client)
    await session.execute(delete(RefreshToken))
    await session.delete(user)
    await session.commit()

    _assert_not_authenticated(await _get_me(client, token))


async def test_me_refuses_expired_token(client, session, clock):
    await create_user(session)
    token = await _login(client)
    clock.now += timedelta(minutes=15)

    _assert_not_authenticated(await _get_me(client, token))


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Basic YW5hOnNlZ3JlZG8="},
        {"Authorization": "Bearer malformado"},
        {
            "Authorization": "Bearer "
            + jwt.encode({"sub": "1", "exp": 4102444800}, "x" * 40, algorithm="HS256")
        },
    ],
    ids=["ausente", "outro esquema", "malformado", "assinatura errada"],
)
async def test_me_refuses_invalid_token(client, headers):
    _assert_not_authenticated(await client.get(ME, headers=headers))
