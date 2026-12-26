import hashlib
from datetime import timedelta

import pytest
from sqlalchemy import func, select

from app.models import LoginAttempt, RefreshToken
from tests.factories import EMAIL, PASSWORD, create_user

LOGIN = "/api/v1/auth/login"


async def _login(client, email: str = EMAIL, password: str = PASSWORD):
    return await client.post(LOGIN, json={"email": email, "password": password})


async def test_login_returns_tokens_and_stores_only_refresh_hash(
    client, session, clock
):
    user = await create_user(session)

    response = await _login(client)

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"access_token", "refresh_token", "token_type"}
    assert body["token_type"] == "bearer"
    stored = (await session.scalars(select(RefreshToken))).one()
    assert stored.app_user_id == user.id
    assert (
        stored.token_hash == hashlib.sha256(body["refresh_token"].encode()).hexdigest()
    )
    assert stored.expires_at == clock.now + timedelta(days=7)
    assert stored.revoked_at is None


async def test_login_ignores_email_case(client, session):
    await create_user(session)

    response = await _login(client, email="ANA@Exemplo.com")

    assert response.status_code == 200


async def test_login_failures_return_same_401(client, session):
    await create_user(session)
    await create_user(session, email="inativa@exemplo.com", active=False)

    responses = [
        await _login(client, email="ninguem@exemplo.com"),
        await _login(client, password="senha-errada"),
        await _login(client, email="inativa@exemplo.com"),
    ]

    assert [response.status_code for response in responses] == [401, 401, 401]
    assert [response.json() for response in responses] == [
        {"detail": "E-mail ou senha inválidos"}
    ] * 3


async def _fail(client, times: int, email: str = EMAIL) -> None:
    for _ in range(times):
        response = await _login(client, email=email, password="senha-errada")
        assert response.status_code == 401


async def _count_failures(session, email: str = EMAIL) -> int:
    query = (
        select(func.count())
        .select_from(LoginAttempt)
        .where(LoginAttempt.email == email)
    )
    return await session.scalar(query)


async def test_five_failures_block_login_until_15_minutes_after_last(
    client, session, clock
):
    await create_user(session)
    await _fail(client, 4)
    clock.now += timedelta(minutes=10)
    await _fail(client, 1)

    clock.now += timedelta(minutes=14)
    blocked = await _login(client)

    assert blocked.status_code == 429
    assert blocked.json() == {"detail": "Muitas tentativas, tente mais tarde"}
    assert await _count_failures(session) == 5

    clock.now += timedelta(minutes=1)
    assert (await _login(client)).status_code == 200


async def test_successful_login_clears_failures_of_that_email(client, session):
    await create_user(session)
    await _fail(client, 4)
    await _fail(client, 1, email="outra@exemplo.com")

    assert (await _login(client)).status_code == 200

    assert await _count_failures(session) == 0
    assert await _count_failures(session, "outra@exemplo.com") == 1


async def test_login_deletes_failures_older_than_window_plus_lock(
    client, session, clock
):
    await _fail(client, 2)
    clock.now += timedelta(minutes=30, seconds=1)

    await _fail(client, 1)

    assert await _count_failures(session) == 1


async def test_unknown_email_is_also_blocked(client):
    await _fail(client, 5, email="ninguem@exemplo.com")

    assert (await _login(client, email="ninguem@exemplo.com")).status_code == 429


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"email": EMAIL},
        {"password": PASSWORD},
        {"email": "ana", "password": PASSWORD},
    ],
    ids=["vazio", "sem senha", "sem e-mail", "e-mail inválido"],
)
async def test_invalid_login_body_returns_422(client, body):
    assert (await client.post(LOGIN, json=body)).status_code == 422
