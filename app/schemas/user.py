from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class UserCreate(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=50
    )

    password: str = Field(
        min_length=8,
        max_length=128
    )


class UserLogin(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=50
    )

    password: str = Field(
        min_length=8,
        max_length=128
    )


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

    refresh_token: str | None = None

    refresh_token_expires_at: datetime | None = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str