from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.auth import get_current_user

from app.crud import payment as payment_crud
from app.schemas.payment import (
    PaymentCreate,
    PaymentCreateResponse,
    PaymentRead
)

from app.models.models import User


router = APIRouter(prefix="/payments", tags=["Payments"])


# CREATE PAYMENT
#======================
@router.post("/orders/{order_id}",response_model=PaymentCreateResponse,status_code=status.HTTP_201_CREATED)
async def create_payment(
    order_id: int,
    data: PaymentCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await payment_crud.create_payment(
        user_id=user.id,
        order_id=order_id,
        data=data,
        db=db
    )


# VERIFY PAYMENT (WEBHOOK SAFE)
#================================
@router.post("/verify", response_model=PaymentRead)
async def verify_payment(
    authority: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    return await payment_crud.verify_payment(
        authority=authority,
        db=db
    )


# GET SINGLE PAYMENT
#======================
@router.get("/{payment_id}", response_model=PaymentRead)
async def get_payment(
    payment_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await payment_crud.get_payment(
        user_id=user.id,
        payment_id=payment_id,
        db=db
    )


# LIST PAYMENTS
#=================================
@router.get("/", response_model=list[PaymentRead])
async def get_my_payments(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await payment_crud.get_my_payments(
        user_id=user.id,
        db=db
    )