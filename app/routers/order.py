from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.auth import get_current_user

from app.crud.order import (
    create_order,
    get_order,
    get_my_orders,
    update_order,
    delete_order
)

from app.schemas.order import OrderUpdate, OrderResponse
from app.models.models import User
from app.core.enums import OrderSort

router = APIRouter(prefix="/orders",tags=["Orders"])


# CREATE ORDER
#================
@router.post("/",response_model=OrderResponse,status_code=status.HTTP_201_CREATED)
async def create(user: User = Depends(get_current_user),
                 db: AsyncSession = Depends(get_db)):
    return await create_order(user.id, db)


# GET ONE ORDER
#===============
@router.get("/{order_id}",response_model=OrderResponse)
async def get_one(
    order_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await get_order(user.id, order_id, db)


# GET MY ORDERS
#==============
@router.get("/",response_model=list[OrderResponse])
async def my_orders(
    sort: OrderSort = OrderSort.desc,
    skip: int = 0,
    limit: int = 20,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await get_my_orders(user.id, db, sort, skip, limit)


# UPDATE ORDER
#=============
@router.patch("/{order_id}",response_model=OrderResponse)
async def update(
    order_id: int,
    data: OrderUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await update_order(user.id, order_id, data, db)


# DELETE ORDER
#==============
@router.delete("/{order_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete(
    order_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await delete_order(user.id, order_id, db)