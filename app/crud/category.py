from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from app.models.models import Category,Product
from app.schemas.category import (
    CreateCategory,
    CategoryUpdate,
)

from app.exceptions import (
    InternalServerError,
    NotFoundError,
    ConflictError,
)

from app.core.logger import logger


# HELPER
# =====================================================

async def get_category_by_id(
    category_id: int,
    db: AsyncSession
):

    result = await db.execute(
        select(Category).where(
            Category.id == category_id
        )
    )

    category = result.scalar_one_or_none()

    if not category:
        raise NotFoundError(
            "Category not found"
        )

    return category


async def create_category(category_data: CreateCategory,
                        db: AsyncSession):
    if category_data.parent_id is not None:
        parent = await db.get(Category, category_data.parent_id)
        if not parent:
            raise ConflictError("Parent category not found")

    result = await db.execute(select(Category).where(Category.name == category_data.name))
    if result.scalar_one_or_none():
        raise ConflictError("Category already exists")


    category = Category(
        name=category_data.name, 
        parent_id=category_data.parent_id
    )

    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category

# READ ALL CATEGORIES
# ===========================
async def read_categories(
    db: AsyncSession
):

    result = await db.execute(select(Category))

    return result.scalars().all()



# UPDATE CATEGORY
# ===================
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: AsyncSession
):

    category = await get_category_by_id( category_id, db)


    if (category_data.name and category_data.name != category.name):

        existing = await db.execute(
            select(Category).where(Category.name == category_data.name,Category.id != category_id ) )

        if existing.scalar_one_or_none():

            raise ConflictError("Category name already exists")

    update_data = (category_data.model_dump( exclude_unset=True ))


    for key, value in update_data.items():

        setattr(category,  key, value)

    try:
        await db.commit()
        await db.refresh(category)
        return category

    except SQLAlchemyError as e:

        await db.rollback()
        logger.exception( "Update category failed")
        raise InternalServerError( "Failed to update category" ) from e

# DELETE CATEGORY
# =======================
async def delete_category(
    category_id: int,
    db: AsyncSession
):
    category = await get_category_by_id(category_id, db)
    if not category:
        raise ConflictError("Category not found")

    result = await db.execute(
        select(Category.id)
        .where(Category.parent_id == category_id)
        .where(Category.id != category_id)
    )
    child_ids = result.scalars().all()

    if child_ids:
        raise ConflictError(
            f"Category has {len(child_ids)} children. Delete them first: {child_ids}"
        )

    products_result = await db.execute(
        select(Product.id).where(Product.category_id == category_id)
    )
    product_ids = products_result.scalars().all()

    if product_ids:
        raise ConflictError(
            f"Category has {len(product_ids)} products. Delete them first: {product_ids}"
        )

    try:
        print(f"Deleting category: id={category.id}, name={category.name}")
        await db.delete(category)
        await db.commit()
        print(f"Successfully deleted category {category_id}")
        return True

    except SQLAlchemyError as e:
        await db.rollback()
        logger.exception("Delete category failed")
        print(f"SQLAlchemyError details: {e}")
        raise InternalServerError(f"Failed to delete category: {str(e)}") from e