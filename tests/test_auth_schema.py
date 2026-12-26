from sqlalchemy import inspect


def _describe(sync_connection) -> dict[str, set[tuple[tuple[str, ...], bool]]]:
    inspector = inspect(sync_connection)
    return {
        table: {
            (tuple(index["column_names"]), index["unique"])
            for index in inspector.get_indexes(table)
        }
        for table in ("app_user", "refresh_token", "login_attempt")
    }


async def test_migration_creates_auth_tables_and_indexes(connection):
    indexes = await connection.run_sync(_describe)

    assert (("email",), True) in indexes["app_user"]
    assert (("token_hash",), True) in indexes["refresh_token"]
    assert (("app_user_id",), False) in indexes["refresh_token"]
    assert (("email", "attempted_at"), False) in indexes["login_attempt"]
