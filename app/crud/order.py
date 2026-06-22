from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError

from app.models.models import Order, Customer
from app.schemas.order import OrderUpdate
from app.exceptions import NotFoundError, ConflictError, InternalServerError
from app.core.logger import logger
from app.core.enums import OrderStatus, OrderSort


VALID_TRANSITIONS = {
    OrderStatus.draft: [OrderStatus.pending, OrderStatus.cancelled],
    OrderStatus.pending: [OrderStatus.paid],
    OrderStatus.paid: [OrderStatus.shipped],
    OrderStatus.shipped: [OrderStatus.delivered],
    OrderStatus.delivered: [],
    OrderStatus.cancelled: [],
}

IMMUTABLE_STATUSES = {
    OrderStatus.paid,
    OrderStatus.shipped,
    OrderStatus.delivered
}


# HELPERS
# =========================

async def get_customer_by_user_id(user_id: int, db: AsyncSession) -> Customer:
    result = await db.execute(
        select(Customer).where(Customer.user_id == user_id)
    )
    customer = result.scalar_one_or_none()

    if not customer:
        raise NotFoundError("Customer not found")

    return customer


async def get_order_or_404(customer_id: int, order_id: int, db: AsyncSession, load_items: bool = False) -> Order:
    query = select(Order).where(
        and_(Order.id == order_id, Order.customer_id == customer_id))

    if load_items:
        query = query.options(selectinload(Order.order_items))

    result = await db.execute(query)
    order = result.scalar_one_or_none()

    if not order:
        raise NotFoundError("Order not found")

    return order


def _validate_transition(current: OrderStatus, new: OrderStatus):
    if new not in VALID_TRANSITIONS.get(current, []):
        raise ConflictError(f"Invalid transition: {current} → {new}")


# CREATE
# =========================

async def create_order(user_id: int, db: AsyncSession) -> Order:
    customer = await get_customer_by_user_id(user_id, db)

    try:
        order = Order(
            customer_id=customer.id,
            status=OrderStatus.draft,
            total_amount=0
        )

        db.add(order)
        await db.commit()
        await db.refresh(order)

        logger.info(f"Order created: {order.id}")
        return order

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("create_order failed")
        raise InternalServerError("Failed to create order")
    

# READ
# =========================

async def get_order(user_id: int, order_id: int, db: AsyncSession) -> Order:
    customer = await get_customer_by_user_id(user_id, db)
    return await get_order_or_404(customer.id, order_id, db)


async def get_my_orders(user_id: int, db: AsyncSession, sort: OrderSort = OrderSort.desc, skip: int = 0, limit: int = 20):
    customer = await get_customer_by_user_id(user_id, db)

    query = (
        select(Order)
        .where(Order.customer_id == customer.id)
        .options(selectinload(Order.order_items))
        .order_by(Order.order_date.asc() if sort == OrderSort.asc else Order.order_date.desc())
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    return result.scalars().all()



# UPDATE
# =========================

async def update_order(user_id: int, order_id: int, data: OrderUpdate, db: AsyncSession) -> Order:
    customer = await get_customer_by_user_id(user_id, db)
    order = await get_order_or_404(customer.id, order_id, db)

    if order.status in IMMUTABLE_STATUSES:
        raise ConflictError("Order is immutable")

    update_data = data.model_dump(exclude_unset=True)

    if "status" in update_data:
        new_status = OrderStatus(update_data["status"])
        _validate_transition(order.status, new_status)
        update_data["status"] = new_status

    try:
        for k, v in update_data.items():
            setattr(order, k, v)

        await db.commit()
        await db.refresh(order)

        logger.info(f"Order updated: {order.id}")
        return order

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("update_order failed")
        raise InternalServerError("Failed to update order")



# DELETE
# ==========
async def delete_order(user_id: int, order_id: int, db: AsyncSession) -> None:
    customer = await get_customer_by_user_id(user_id, db)
    order = await get_order_or_404(customer.id, order_id, db)

    try:
        await db.delete(order)
        await db.commit()

        logger.info(f"Order deleted: {order.id}")

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("delete_order failed")
        raise InternalServerError("Failed to delete order")