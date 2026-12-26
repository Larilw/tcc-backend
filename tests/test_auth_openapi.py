async def _operations(client) -> tuple[dict, dict, dict]:
    schema = (await client.get("/openapi.json")).json()
    login = schema["paths"]["/api/v1/auth/login"]["post"]
    me = schema["paths"]["/api/v1/auth/me"]["get"]
    return login, me, schema["components"]["securitySchemes"]


async def test_auth_endpoints_are_documented(client):
    login, me, schemes = await _operations(client)

    assert login["tags"] == me["tags"] == ["Autenticação"]
    assert set(login["responses"]) == {"200", "401", "422", "429"}
    assert set(me["responses"]) == {"200", "401"}
    assert "security" not in login
    assert me["security"] == [{"Bearer": []}]
    assert schemes["Bearer"]["type"] == "http"
    assert schemes["Bearer"]["scheme"] == "bearer"
