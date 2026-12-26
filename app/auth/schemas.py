from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr

from app.models import Role

NormalizedEmail = Annotated[EmailStr, AfterValidator(str.lower)]  # D-09


class LoginRequest(BaseModel):
    email: NormalizedEmail
    password: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class CurrentUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: Role
