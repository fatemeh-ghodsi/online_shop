from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.auth import get_current_user

from app.crud.orderitem import (
    create_order_item,
    get_order_with_items,
    get_order_item,
    update_order_item,
    delete_order_item
)

from app.schemas.orderitem import (
    OrderItemCreate,
    OrderItemResponse,
    OrderItemUpdate
)

from app.models.models import User

router = APIRouter(prefix="/orders",tags=["Order Items"])


# GET ORDER WITH ITEMS
#=====================
@router.get("/{order_id}/items",response_model=list[OrderItemResponse])
async def get_items(
    order_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    order = await get_order_with_items(user.id, order_id, db)
    return order.order_items


# CREATE ITEM
#============
@router.post("/{order_id}/items",response_model=OrderItemResponse,status_code=status.HTTP_201_CREATED)
async def create_item(
    order_id: int,
    data: OrderItemCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await create_order_item(user.id, order_id, data, db)


# GET SINGLE ITEM
#=================
@router.get("/{order_id}/items/{item_id}",response_model=OrderItemResponse)
async def get_item(
    order_id: int,
    item_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    item = await get_order_item(user.id, item_id, db)


    return item


# UPDATE ITEM
#============
@router.patch("/{order_id}/items/{item_id}", response_model=OrderItemResponse)
async def update_item(
    order_id: int,
    item_id: int,
    data: OrderItemUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await update_order_item(
        user.id,
        item_id,
        data.quantity,
        db
    )


# DELETE ITEM
@router.delete("/{order_id}/items/{item_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    order_id: int,
    item_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await delete_order_item(user.id, item_id, db)