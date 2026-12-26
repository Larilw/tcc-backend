import pytest
from fastapi import Depends

from app.auth.dependencies import require_admin
from app.models import Role
from tests.factories import EMAIL, PASSWORD, create_user


@pytest.fixture
def admin_route(api) -> str:
    api.add_api_route(
        "/so-admin", lambda: {"ok": True}, dependencies=[Depends(require_admin)]
    )
    return "/so-admin"


async def _get_as(client, session, route: str, role: Role):
    await create_user(session, role=role)
    login = await client.post(
        "/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD}
    )
    token = login.json()["access_token"]
    return await client.get(route, headers={"Authorization": f"Bearer {token}"})


async def test_manager_is_refused_on_admin_route(client, session, admin_route):
    response = await _get_as(client, session, admin_route, Role.MANAGER)

    assert response.status_code == 403
    assert response.json() == {"detail": "Acesso negado"}


async def test_admin_is_accepted_on_admin_route(client, session, admin_route):
    response = await _get_as(client, session, admin_route, Role.ADMIN)

    assert response.status_code == 200


async def test_admin_route_requires_authentication(client, admin_route):
    assert (await client.get(admin_route)).status_code == 401
