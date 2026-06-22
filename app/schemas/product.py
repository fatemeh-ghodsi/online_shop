from pydantic import BaseModel, ConfigDict
from decimal import Decimal

from pydantic import Field

class CreateProduct(BaseModel):
    category_id: int = Field(gt=0)

    product_name: str
    price: Decimal
    description: str | None = None
    stock_quantity: int


class ProductUpdate(BaseModel):
    product_name: str | None = None
    price: Decimal | None = None
    description: str | None = None
    stock_quantity: int | None = None
    category_id: int |None=None



class ProductResponse(BaseModel):
    id: int
    product_name: str
    price: Decimal
    description: str | None = None
    stock_quantity: int
    category_id: int   
    image: str | None = None

    model_config = ConfigDict(from_attributes=True)