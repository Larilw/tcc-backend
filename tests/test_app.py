from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_openapi_schema_is_published():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["openapi"].startswith("3.")


def test_docs_page_is_available():
    response = client.get("/docs")

    assert response.status_code == 200
