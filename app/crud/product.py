import os
import uuid
from pathlib import Path
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import UploadFile

from app.schemas.product import CreateProduct, ProductUpdate
from app.models.models import Product,Category

from app.exceptions import (
    NotFoundError,
    ConflictError,
    InvalidFileError,
    InternalServerError
)
from app.core.logger import logger


# CONFIG
# =========================
UPLOAD_DIR = Path("uploads")
MAX_SIZE = 2 * 1024 * 1024  # 2MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


# HELPERS
# =========================
def save_file(file: UploadFile) -> str:
    if not UPLOAD_DIR.exists():
        UPLOAD_DIR.mkdir(parents=True)

    ext = Path(file.filename).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise InvalidFileError("Invalid file extension")

    file.file.seek(0, os.SEEK_END)
    size = file.file.tell()
    file.file.seek(0)

    if size > MAX_SIZE:
        raise InvalidFileError("File too large")

    filename = f"{uuid.uuid4()}{ext}"
    path = UPLOAD_DIR / filename

    with open(path, "wb") as buffer:
        buffer.write(file.file.read())

    return str(path)


def delete_file(path: str | None):
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except Exception as e:
            logger.warning(f"Failed to delete file {path}: {e}")


# CREATE PRODUCT
# =========================
async def create_product(
    product: CreateProduct,
    file: UploadFile | None,
    db: AsyncSession
):

    result = await db.execute(
        select(Product).where(Product.product_name == product.product_name)
    )

    if result.scalar_one_or_none():
        raise ConflictError("Product already exists")

    image_path = None

    try:
        if file:
            image_path = save_file(file)

        db_product = Product(
            product_name=product.product_name,
            price=product.price,
            description=product.description,
            stock_quantity=product.stock_quantity,
            category_id=product.category_id,
            image=image_path
        )

        db.add(db_product)
        await db.commit()
        await db.refresh(db_product)

        return db_product

    except SQLAlchemyError as e:
        await db.rollback()
        delete_file(image_path)
        logger.exception("Create product failed")
        raise InternalServerError("Failed to create product") from e



# READ PRODUCTS
# =========================
async def read_product(
    db: AsyncSession,
    search: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    limit: int = 20,
    offset: int = 0,
):

    query = select(Product)

    if search:
        query = query.where(
            or_(
                Product.product_name.ilike(f"%{search}%"),
                Product.description.ilike(f"%{search}%")
            )
        )

    if min_price is not None:
        query = query.where(Product.price >= min_price)

    if max_price is not None:
        query = query.where(Product.price <= max_price)

    query = query.offset(offset).limit(limit)

    result = await db.execute(query)
    return result.scalars().all()



# UPDATE PRODUCT
# =========================
async def update_product(
    product_id: int,
    product_update_data: ProductUpdate,
    file: UploadFile | None,
    db: AsyncSession,
):

    result = await db.execute(
        select(Product)
        .where(Product.id == product_id)
    )

    db_product = result.scalar_one_or_none()

    if not db_product:
        raise NotFoundError("Product not found")


    if product_update_data.product_name:

        dup = await db.execute(
            select(Product)
            .where(
                Product.product_name == product_update_data.product_name,
                Product.id != product_id
            )
        )

        if dup.scalar_one_or_none():
            raise ConflictError(
                "Product name already exists"
            )


    if product_update_data.category_id is not None:
        if product_update_data.category_id <= 0:
            raise ConflictError("Invalid category_id")
        category_result = await db.execute(
        select(Category).where(Category.id == product_update_data.category_id))
        category = category_result.scalar_one_or_none()
        if not category:
            raise NotFoundError("Category not found")


    old_image = db_product.image
    new_image = None


    try:
    # 1. update fields except image-related logic
        update_data = product_update_data.model_dump(exclude_unset=True)
        update_data.pop("image", None)
        for key, value in update_data.items():
            setattr(db_product, key, value)
        if file:
                new_image = save_file(file)
                db_product.image = new_image
        await db.commit()
        await db.refresh(db_product)
        if new_image and old_image:
                delete_file(old_image)
        logger.info(f"Product updated: {product_id}")

        return db_product


    except SQLAlchemyError as e:

        await db.rollback()

        if new_image:
            delete_file(new_image)


        logger.exception(  "Update product failed")

        raise InternalServerError( "Failed to update product") from e
        
# DELETE PRODUCT
# =========================
async def delete_product(
    product_id: int,
    db: AsyncSession
):

    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )

    db_product = result.scalar_one_or_none()

    if not db_product:
        raise NotFoundError("Product not found")

    try:
        old_image = db_product.image

        await db.delete(db_product)
        await db.commit()

        delete_file(old_image)

        return True

    except SQLAlchemyError as e:
        await db.rollback()
        logger.exception("Delete product failed")
        raise InternalServerError("Failed to delete product") from e