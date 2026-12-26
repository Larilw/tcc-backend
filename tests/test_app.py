from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app, create_app

client = TestClient(app)

FRONT = "http://front.test"


def _preflight(origin: str):
    cors_client = TestClient(
        create_app(Settings(_env_file=None, database_url="x", cors_origins=[FRONT]))
    )
    return cors_client.options(
        "/openapi.json",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )


def test_openapi_schema_is_published():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["openapi"].startswith("3.")


def test_docs_page_is_available():
    response = client.get("/docs")

    assert response.status_code == 200


def test_cors_allows_configured_origin():
    response = _preflight(FRONT)

    assert response.headers.get("access-control-allow-origin") == FRONT


def test_cors_blocks_unknown_origin():
    response = _preflight("http://other.test")

    assert "access-control-allow-origin" not in response.headers
