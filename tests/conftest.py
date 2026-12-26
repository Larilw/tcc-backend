import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class _TestSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    test_database_url: str


# Os testes usam sempre o banco de testes (TEST_DATABASE_URL), nunca o de desenvolvimento.
# Precisa rodar antes de qualquer import de app.*, que lê DATABASE_URL.
os.environ["DATABASE_URL"] = _TestSettings().test_database_url
