import pytest
from pydantic import ValidationError

from app.config import Settings

DB_URL = "postgresql+asyncpg://user:pass@host:5432/db"


def test_database_url_is_read_from_environment(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DB_URL)

    assert Settings(_env_file=None).database_url == DB_URL


def test_database_url_is_required(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_cors_origins_are_read_as_json_list(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", '["http://a.test", "http://b.test"]')

    settings = Settings(_env_file=None, database_url=DB_URL)

    assert settings.cors_origins == ["http://a.test", "http://b.test"]


def test_cors_origins_default_to_none_allowed(monkeypatch):
    monkeypatch.delenv("CORS_ORIGINS", raising=False)

    settings = Settings(_env_file=None, database_url=DB_URL)

    assert settings.cors_origins == []


def test_jwt_secret_is_required(monkeypatch):
    monkeypatch.delenv("JWT_SECRET")

    with pytest.raises(ValidationError):
        Settings(_env_file=None, database_url=DB_URL)


def test_auth_limits_have_documented_defaults():
    settings = Settings(_env_file=None, database_url=DB_URL)

    assert settings.access_token_minutes == 15
    assert settings.refresh_token_days == 7
    assert settings.login_max_failures == 5
    assert settings.login_window_minutes == 15
    assert settings.login_lock_minutes == 15
