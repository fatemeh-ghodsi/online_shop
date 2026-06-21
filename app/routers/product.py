from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    UploadFile,
    status,
    HTTPException,
)

from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.dependencies import require_admin
from app.models.models import User

from app.crud.product import (
    create_product,
    delete_product,
    read_product,
    update_product,
)

from app.schemas.product import (
    CreateProduct,
    ProductResponse,
    ProductUpdate,
)

router = APIRouter(prefix="/product", tags=["products"])



# CREATE (ADMIN ONLY)
# =========================
@router.post("/", response_model=ProductResponse)
async def create_product_router(
    product_name: str = Form(...),
    price: str = Form(...),  
    description: str | None = Form(None),
    stock_quantity: int = Form(...),
    category_id:int=Form(...),
    file: UploadFile | None = File(None),
    
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    product_data = CreateProduct(
        product_name=product_name,
        price=Decimal(price),   
        description=description,
        stock_quantity=stock_quantity,
        category_id=category_id,
    )

    return await create_product(
        product=product_data,
        file=file,
        db=db,
    )



# READ (PUBLIC)
# =========================
@router.get("/", response_model=list[ProductResponse])
async def read_product_router(
    search: str | None = None,
    max_price: Decimal | None = None,
    min_price: Decimal | None = None,
    limit: int = 20,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    return await read_product(
        db=db,
        search=search,
        max_price=max_price,
        min_price=min_price,
        limit=limit,
        offset=offset,
    )



# UPDATE (ADMIN ONLY)
# =========================
@router.put("/{product_id}", response_model=ProductResponse)
async def update_product_router(
    product_id: int,
    product_name: str | None = Form(None),
    category_id:int|None=Form(None),
    price: str | None = Form(None),   
    description: str | None = Form(None),
    stock_quantity: int | None = Form(None),
    file: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    product_update_data = ProductUpdate(
        product_name=product_name,
        price=Decimal(price) if price else None,
        description=description,
        stock_quantity=stock_quantity,
        category_id=category_id
    )
    if not product_update_data.model_dump(exclude_unset=True):
        raise HTTPException(400, "No update data provided")

    return await update_product(
    product_id=product_id,
    product_update_data=product_update_data,
    file=file,
    db=db,
)



# DELETE (ADMIN ONLY)
# =========================
@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product_router(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    await delete_product(product_id=product_id, db=db)
    return