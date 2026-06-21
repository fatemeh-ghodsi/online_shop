from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError

from app.models.models import OrderItem, Product, Order, Customer
from app.schemas.orderitem import OrderItemCreate
from app.exceptions import NotFoundError, NotAvailable, ConflictError, InternalServerError
from app.core.enums import OrderStatus
from app.core.logger import logger



# CONSTANTS
# =========================

MODIFIABLE_STATUSES = {
    OrderStatus.draft,
    OrderStatus.pending
}



# HELPERS
# =========================

async def _get_customer(user_id: int, db: AsyncSession) -> Customer:
    result = await db.execute(
        select(Customer).where(Customer.user_id == user_id)
    )
    customer = result.scalar_one_or_none()

    if not customer:
        raise NotFoundError("Customer not found")

    return customer


async def _get_order_for_update(customer_id: int, order_id: int, db: AsyncSession) -> Order:
    result = await db.execute(
        select(Order)
        .where(
            Order.id == order_id,
            Order.customer_id == customer_id
        )
        
    )

    order = result.scalar_one_or_none()

    if not order:
        raise NotFoundError("Order not found")

    if order.status not in MODIFIABLE_STATUSES:
        raise ConflictError("Order cannot be modified")

    return order


async def _get_product_locked(product_id: int, db: AsyncSession) -> Product:
    result = await db.execute(
        select(Product)
        .where(Product.id == product_id)
        .with_for_update()
    )

    product = result.scalar_one_or_none()

    if not product:
        raise NotFoundError("Product not found")

    return product


async def _get_order_item(customer_id: int, item_id: int, db: AsyncSession) -> OrderItem:
    result = await db.execute(
        select(OrderItem)
        .join(Order, Order.id == OrderItem.order_id)
        .where(
            OrderItem.id == item_id,
            Order.customer_id == customer_id
        )
    )

    item = result.scalar_one_or_none()

    if not item:
        raise NotFoundError("Order item not found")

    return item



# CREATE
# =========================

async def create_order_item(
    user_id: int,
    order_id: int,
    order_data: OrderItemCreate,
    db: AsyncSession
) -> OrderItem:

    customer = await _get_customer(user_id, db)
    order = await _get_order_for_update(customer.id, order_id, db)

    if order_data.quantity <= 0:
        raise ConflictError("Quantity must be greater than zero")

    product = await _get_product_locked(order_data.product_id, db)

    if product.stock_quantity < order_data.quantity:
        raise NotAvailable("Not enough stock")

    try:
        item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=order_data.quantity,
            unit_price=product.price
        )

        product.stock_quantity -= order_data.quantity
        order.total_amount += order_data.quantity * product.price

        db.add(item)

        await db.commit()
        await db.refresh(item)

        logger.info(f"Order item created: {item.id}")
        return item

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("create_order_item failed")
        raise InternalServerError("Failed to create order item")



# GET WITH ITEMS
# =========================

async def get_order_with_items(
    user_id: int,
    order_id: int,
    db: AsyncSession
) -> Order:

    customer = await _get_customer(user_id, db)

    result = await db.execute(
        select(Order)
        .where(
            Order.id == order_id,
            Order.customer_id == customer.id
        )
        .options(selectinload(Order.order_items))
    )

    order = result.scalar_one_or_none()

    if not order:
        raise NotFoundError("Order not found")

    return order



# GET ITEM
# =========================

async def get_order_item(
    user_id: int,
    item_id: int,
    db: AsyncSession
) -> OrderItem:

    customer = await _get_customer(user_id, db)
    return await _get_order_item(customer.id, item_id, db)



# UPDATE
# =========================

async def update_order_item(
    user_id: int,
    item_id: int,
    quantity: int,
    db: AsyncSession
) -> OrderItem:

    if quantity <= 0:
        raise ConflictError("Quantity must be greater than zero")

    customer = await _get_customer(user_id, db)
    item = await _get_order_item(customer.id, item_id, db)

    order = await _get_order_for_update(customer.id, item.order_id, db)
    product = await _get_product_locked(item.product_id, db)

    diff = quantity - item.quantity

    try:
        if diff > 0:
            if product.stock_quantity < diff:
                raise NotAvailable("Not enough stock")
            product.stock_quantity -= diff
        else:
            product.stock_quantity += abs(diff)

        order.total_amount += diff * item.unit_price
        item.quantity = quantity

        await db.commit()
        await db.refresh(item)

        logger.info(f"Order item updated: {item.id}")
        return item

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("update_order_item failed")
        raise InternalServerError("Failed to update order item")



# DELETE
# =========================

async def delete_order_item(
    user_id: int,
    item_id: int,
    db: AsyncSession
) -> bool:

    customer = await _get_customer(user_id, db)
    item = await _get_order_item(customer.id, item_id, db)

    order = await _get_order_for_update(customer.id, item.order_id, db)
    product = await _get_product_locked(item.product_id, db)

    try:
        product.stock_quantity += item.quantity
        order.total_amount -= item.quantity * item.unit_price

        if order.total_amount < 0:
            order.total_amount = 0

        await db.delete(item)
        await db.commit()

        logger.info(f"Order item deleted: {item.id}")
        return True

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("delete_order_item failed")
        raise InternalServerError("Failed to delete order item")