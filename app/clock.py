from datetime import UTC, datetime


def get_now() -> datetime:
    """Hora atual como dependência, para os testes controlarem o relógio."""
    return datetime.now(UTC)
