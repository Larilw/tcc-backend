from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """Corpo dos erros da API (D-01)."""

    detail: str
