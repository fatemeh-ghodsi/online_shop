from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class CustomerCreate(BaseModel):
    name: str
    family: str
    phone_number: str = Field(
        ...,
        min_length=11,
        max_length=11
    )


class CustomerResponse(BaseModel):
    id: int
    name: str
    family: str
    phone_number: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class CustomerUpdate(BaseModel):
    name: str | None = None
    family: str | None = None

    phone_number: str | None = Field(
        default=None,
        min_length=11,
        max_length=11
    )