from sqlalchemy import select, and_, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.models.models import Address, Customer
from app.schemas.address import CreateAddress, UpdateAddress
from app.exceptions import NotFoundError, InternalServerError, ConflictError
from app.core.logger import logger



# HELPERS
# =========================

async def get_customer_or_404(customer_id: int, db: AsyncSession):
    customer = await db.scalar(
        select(Customer).where(Customer.id == customer_id)
    )
    if not customer:
        raise NotFoundError("Customer not found")
    return customer


async def get_address_or_404(customer_id: int, address_id: int, db: AsyncSession):
    address = await db.scalar(select(Address).where(
            and_(
                Address.id == address_id,
                Address.customer_id == customer_id
            )
        )
    )
    if not address:
        raise NotFoundError("Address not found")
    return address



# CREATE
# =========================

async def create_address_db(customer_id: int, address_schema: CreateAddress, db: AsyncSession):
    await get_customer_or_404(customer_id, db)

    try:
        data = address_schema.model_dump(exclude_unset=True)

        if data.get("is_default") is True:
            await db.execute(update(Address).where(Address.customer_id == customer_id)
                            .values(is_default=False)
    )

        address = Address(customer_id=customer_id, **data)
        db.add(address)

        await db.commit()
        await db.refresh(address)

        return address

    except IntegrityError as e:
        await db.rollback()
        logger.exception("Create address integrity error")
        raise ConflictError("Address conflict") from e

    except Exception as e:
        await db.rollback()
        logger.exception("Create address failed")
        raise InternalServerError("Failed to create address") from e



# READ
# =========================

async def read_addresses_db(customer_id: int, db: AsyncSession):
    await get_customer_or_404(customer_id, db)

    return (
        await db.execute(
            select(Address).where(Address.customer_id == customer_id)
        )
    ).scalars().all()



# UPDATE
# =========================

async def update_address_db(customer_id: int, address_id: int, address_schema: UpdateAddress, db: AsyncSession):
    address = await get_address_or_404(customer_id, address_id, db)

    try:
        data = address_schema.model_dump(exclude_unset=True)

        if data.get("is_default") is True:
            await db.execute(
                update(Address)
                .where(
                    and_(
                        Address.customer_id == customer_id,
                        Address.id != address_id
                    )
                )
                .values(is_default=False)
            )

        for k, v in data.items():
            setattr(address, k, v)

        await db.commit()
        await db.refresh(address)

        return address

    except IntegrityError as e:
        await db.rollback()
        logger.exception("Update address integrity error")
        raise ConflictError("Address update conflict") from e

    except Exception as e:
        await db.rollback()
        logger.exception("Update address failed")
        raise InternalServerError("Failed to update address") from e


# DELETE
# =========================

async def delete_address_db(customer_id: int, address_id: int, db: AsyncSession):
    address = await get_address_or_404(customer_id, address_id, db)

    try:
        await db.delete(address)
        await db.commit()
        return True

    except IntegrityError as e:
        await db.rollback()
        logger.exception("Delete address integrity error")
        raise ConflictError("Delete conflict") from e

    except Exception as e:
        await db.rollback()
        logger.exception("Delete address failed")
        raise InternalServerError("Failed to delete address") from e