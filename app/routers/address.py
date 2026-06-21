from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

from app.schemas.address import (
    CreateAddress,
    AddressResponse,
    UpdateAddress,
)

from app.crud.address import (
    create_address_db,
    read_addresses_db,
    update_address_db,
    delete_address_db,
)

router = APIRouter(
    prefix="/customers/{customer_id}/addresses",tags=["addresses"],)


# CREATE ADDRESS
# ==============

@router.post( "/",response_model=AddressResponse,status_code=status.HTTP_201_CREATED,)
async def create_address_router(
    customer_id: int,
    address: CreateAddress,
    db: AsyncSession = Depends(get_db),
):
    return await create_address_db(
        customer_id=customer_id,
        address_schema=address,
        db=db,
    )



# GET ALL CUSTOMER ADDRESSES
# ==========================

@router.get( "/",response_model=list[AddressResponse],)
async def read_addresses_router(
    customer_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await read_addresses_db(
        customer_id=customer_id,
        db=db,
    )


# UPDATE ADDRESS
# ===============

@router.put("/{address_id}",
    response_model=AddressResponse,
)
async def update_address_router(
    customer_id: int,
    address_id: int,
    address: UpdateAddress,
    db: AsyncSession = Depends(get_db),
):
    return await update_address_db(
        customer_id=customer_id,
        address_id=address_id,
        address_schema=address,
        db=db,
    )



# DELETE ADDRESS
# ===============

@router.delete( "/{address_id}", status_code=status.HTTP_204_NO_CONTENT,)
async def delete_address_router(
    customer_id: int,
    address_id: int,
    db: AsyncSession = Depends(get_db),
):
    await delete_address_db(
        customer_id=customer_id,
        address_id=address_id,
        db=db,
    )

    return None