from typing import List

from fastapi import (
    APIRouter,
    Depends,
    status,
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import User

from app.db.session import get_db

from app.core.dependencies import require_admin

from app.schemas.category import (
    CreateCategory,
    CategoryResponse,
    CategoryUpdate,
)

from app.crud.category import (
    create_category,
    read_categories,
    update_category,
    delete_category,
    get_category_by_id,
)

router = APIRouter(
    prefix="/categories",
    tags=["categories"],
)



# CREATE (ADMIN)
# =====================================================

@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_category_route(
    category_data: CreateCategory,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if category_data.parent_id == 0:
        category_data.parent_id = None
    return await create_category(
        category_data=category_data,
        db=db,
    )


# READ ALL (PUBLIC)
# =====================================================

@router.get(
    "/",
    response_model=List[CategoryResponse],
)
async def read_categories_route(
    db: AsyncSession = Depends(get_db),
):
    return await read_categories(
        db=db,
    )



# READ ONE (PUBLIC)
# =====================================================

@router.get("/{category_id}",response_model=CategoryResponse,)
async def get_category_by_id_route(
    category_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await get_category_by_id(
        category_id=category_id,
        db=db,
    )



# UPDATE (ADMIN)
# =====================================================

@router.put("/{category_id}",response_model=CategoryResponse,)
async def update_category_route(
    category_id: int,
    category_data: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return await update_category(
        category_id=category_id,
        category_data=category_data,
        db=db,
    )



# DELETE (ADMIN)
# =====================================================

@router.delete("/{category_id}",status_code=status.HTTP_200_OK,)
async def delete_category_route(
    category_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    await delete_category(
        category_id=category_id,
        db=db,
    )

    return {
        "detail": "Category deleted successfully"
    }