from fastapi import (
    APIRouter,
    Depends,
    status,
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

from app.models.models import User

from app.auth import get_current_user
from app.core.dependencies import require_admin

from app.schemas.customer import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
)

from app.crud.customer import (
    create_my_customer,
    get_my_customer,
    update_my_customer,
    delete_my_customer,
    get_all_customers,
    get_customer_by_id,
)

router = APIRouter(
    prefix="/customers",
    tags=["customers"],
)



# USER ROUTES
# =====================================================

@router.post( "/me", response_model=CustomerResponse,status_code=status.HTTP_201_CREATED,)
async def create_my_customer_router(
    customer: CustomerCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await create_my_customer(
        user_id=current_user.id,
        customer=customer,
        db=db,
    )


@router.get("/me",response_model=CustomerResponse,)
async def get_my_customer_router(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await get_my_customer(
        user_id=current_user.id,
        db=db,
    )


@router.put("/me",response_model=CustomerResponse,)
async def update_my_customer_router(
    customer: CustomerUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await update_my_customer(
        user_id=current_user.id,
        customer_data=customer,
        db=db,
    )


@router.delete( "/me",status_code=status.HTTP_200_OK,)
async def delete_my_customer_router(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await delete_my_customer(
        user_id=current_user.id,
        db=db,
    )

    return {
        "detail": "Customer deleted successfully"
    }



# ADMIN ROUTES
# =====================================================

@router.get( "/",response_model=list[CustomerResponse],)
async def get_all_customers_router(
    skip: int = 0,
    limit: int = 20,
    search: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await get_all_customers(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
    )


@router.get("/{customer_id}",response_model=CustomerResponse,)
async def get_customer_by_id_router(
    customer_id: int,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await get_customer_by_id(customer_id=customer_id,db=db  )