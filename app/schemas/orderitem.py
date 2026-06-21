from pydantic import BaseModel, ConfigDict
from typing import Optional
from decimal import Decimal


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int


class OrderItemUpdate(BaseModel):
    quantity: int | None = None 


class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal

    model_config = ConfigDict(from_attributes=True)