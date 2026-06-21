
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.models import Customer, User
from app.schemas.customer import CustomerCreate, CustomerUpdate

from app.exceptions import (
    NotFoundError,
    InternalServerError,
    ConflictError
)

from app.core.logger import logger



# HELPERS
# =========================
async def get_user_by_id(user_id: int, db: AsyncSession):
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()

    if not user:
        raise NotFoundError("User not found")

    return user


async def get_customer_by_user_id(user_id: int, db: AsyncSession):
    result = await db.execute(
        select(Customer).where(Customer.user_id == user_id)
    )
    return result.scalar_one_or_none()


# USER CRUD
# =========================
async def create_my_customer(user_id: int, customer: CustomerCreate, db: AsyncSession):
    print("USER_ID:", user_id)
    result = await db.execute(select(Customer))
    print("ALL CUSTOMERS:", result.scalars().all())

    await get_user_by_id(user_id, db)

    existing = await get_customer_by_user_id(user_id, db)
    if existing:
        raise ConflictError("Customer already exists")

    try:
        db_customer = Customer(
            name=customer.name,
            family=customer.family,
            phone_number=customer.phone_number,
            user_id=user_id
        )

        db.add(db_customer)
        await db.commit()
        await db.refresh(db_customer)

        return db_customer

    except SQLAlchemyError as e:
        await db.rollback()
        logger.exception("create customer failed")
        raise InternalServerError("Failed to create customer") from e


async def get_my_customer(user_id: int, db: AsyncSession):

    await get_user_by_id(user_id, db)

    customer = await get_customer_by_user_id(user_id, db)

    if not customer:
        raise NotFoundError("Customer profile not found")

    return customer


async def update_my_customer(user_id: int, customer_data: CustomerUpdate, db: AsyncSession):

    await get_user_by_id(user_id, db)

    customer = await get_customer_by_user_id(user_id, db)

    if not customer:
        raise NotFoundError("Customer profile not found")

    for k, v in customer_data.model_dump(exclude_unset=True).items():
        setattr(customer, k, v)

    try:
        await db.commit()
        await db.refresh(customer)
        return customer

    except SQLAlchemyError as e:
        await db.rollback()
        logger.exception(str(e))
        raise InternalServerError("Failed to update customer") from e


async def delete_my_customer(user_id: int, db: AsyncSession):

    await get_user_by_id(user_id, db)

    customer = await get_customer_by_user_id(user_id, db)

    if not customer:
        raise NotFoundError("Customer profile not found")

    try:
        await db.delete(customer)
        await db.commit()
        return True

    except SQLAlchemyError as e:

        await db.rollback()
        logger.exception("delete customer failed")
        raise InternalServerError("Failed to delete customer") from e


# ADMIN CRUD
# =========================
async def get_all_customers(

    db: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    search: str | None = None
):
    query = select(Customer)

    if search:
        query = query.where(Customer.name.ilike(f"%{search}%"))

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)

    return result.scalars().all()


async def get_customer_by_id(
    customer_id: int,
    
    db: AsyncSession
):
    result = await db.execute(
        select(Customer).where(Customer.id == customer_id)
    )

    customer = result.scalar_one_or_none()

    if not customer:
        raise NotFoundError("Customer not found")

    return customer