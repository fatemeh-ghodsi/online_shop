from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from app.core.enums import PaymentStatus


class PaymentCreate(BaseModel):
    payment_method: str


    idempotency_key: str = Field(
        min_length=8,
        max_length=64
    )


class PaymentRead(BaseModel):
    id: int
    order_id: int
    amount: Decimal

    payment_method: str
    status: PaymentStatus

    authority: str | None = None
    transaction_id: str | None = None

    model_config = ConfigDict(from_attributes=True)


class PaymentCreateResponse(BaseModel):
    payment_id: int
    authority: str
    payment_url: str