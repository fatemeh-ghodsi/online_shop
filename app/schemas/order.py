from pydantic import BaseModel, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Optional, List

from app.core.enums import OrderStatus



# UPDATE
# =========================

class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None




# RESPONSE
# =========================

class OrderResponse(BaseModel):

    id: int
    customer_id: int
    order_date: datetime
    total_amount: Decimal
    status: OrderStatus

    model_config = ConfigDict(
        from_attributes=True
    )