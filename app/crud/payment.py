import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from app.models.models import Customer, Order, Payment
from app.schemas.payment import PaymentCreate, PaymentCreateResponse, PaymentRead
from app.core.enums import OrderStatus, PaymentStatus
from app.exceptions import NotFoundError, ConflictError, InternalServerError
from app.core.logger import logger
from app.core.config import ZARINPAL_GATEWAY_URL

GATEWAY_URL = ZARINPAL_GATEWAY_URL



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


async def _get_order_locked(customer_id: int, order_id: int, db: AsyncSession) -> Order:
    result = await db.execute(
        select(Order)
        .where(
            Order.id == order_id,
            Order.customer_id == customer_id
        )
        .with_for_update()
    )

    order = result.scalar_one_or_none()

    if not order:
        raise NotFoundError("Order not found")

    return order


async def _get_payment_locked(authority: str, db: AsyncSession) -> Payment:
    result = await db.execute(
        select(Payment)
        .where(Payment.authority == authority)
        .with_for_update()
    )

    payment = result.scalar_one_or_none()

    if not payment:
        raise NotFoundError("Payment not found")

    return payment



# CREATE PAYMENT
# =========================

async def create_payment(
    user_id: int,
    order_id: int,
    data: PaymentCreate,
    db: AsyncSession
) -> PaymentCreateResponse:

    customer = await _get_customer(user_id, db)
    order = await _get_order_locked(customer.id, order_id, db)

    if order.status == OrderStatus.paid:
        raise ConflictError("Order already paid")

    if order.status == OrderStatus.cancelled:
        raise ConflictError("Order cancelled")

    if order.total_amount <= 0:
        raise ConflictError("Invalid order amount")

    try:
        # idempotency check
        existing = await db.execute(
            select(Payment).where(
                Payment.order_id == order.id,
                Payment.idempotency_key == data.idempotency_key
            )
        )

        existing_payment = existing.scalar_one_or_none()

        if existing_payment:
            logger.info("Payment reused (idempotent hit)")

            return PaymentCreateResponse(
                payment_id=existing_payment.id,
                authority=existing_payment.authority,
                payment_url=f"{GATEWAY_URL}/{existing_payment.authority}"
            )

        # prevent duplicate pending payments
        duplicate = await db.execute(
            select(Payment).where(
                Payment.order_id == order.id,
                Payment.status == PaymentStatus.pending
            )
        )

        if duplicate.scalar_one_or_none():
            raise ConflictError("Payment already exists")

        authority = str(uuid.uuid4())

        payment = Payment(
            order_id=order.id,
            amount=order.total_amount,
            payment_method=data.payment_method,
            authority=authority,
            status=PaymentStatus.pending,
            idempotency_key=data.idempotency_key
        )

        order.status = OrderStatus.pending

        db.add(payment)

        await db.commit()
        await db.refresh(payment)

        logger.info(f"Payment created: {payment.id}")

        return PaymentCreateResponse(
            payment_id=payment.id,
            authority=payment.authority,
            payment_url=f"{GATEWAY_URL}/{authority}"
        )

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("create_payment failed")
        raise InternalServerError("Payment creation failed")



# VERIFY PAYMENT (FIXED RETURN CONSISTENCY)
# =========================

async def verify_payment(authority: str, db: AsyncSession) -> PaymentRead:

    try:
        payment = await _get_payment_locked(authority, db)

        if payment.status == PaymentStatus.paid:
            return PaymentRead.model_validate(payment)

        if payment.status != PaymentStatus.pending:
            raise ConflictError("Invalid payment state")

        order_result = await db.execute(
            select(Order)
            .where(Order.id == payment.order_id)
            .with_for_update()
        )

        order = order_result.scalar_one_or_none()

        if not order:
            raise NotFoundError("Order not found")

        if order.status == OrderStatus.paid:
            return PaymentRead.model_validate(payment)

        payment.status = PaymentStatus.paid
        payment.transaction_id = f"TRX-{uuid.uuid4()}"
        order.status = OrderStatus.paid

        await db.commit()
        await db.refresh(payment)

        logger.info(f"Payment verified: {payment.id}")

        return PaymentRead.model_validate(payment)

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("verify_payment failed")
        raise InternalServerError("Payment verification failed")



# GET PAYMENT (CONSISTENT RESPONSE)
# =========================

async def get_payment(user_id: int, payment_id: int, db: AsyncSession) -> PaymentRead:

    customer = await _get_customer(user_id, db)

    result = await db.execute(
        select(Payment)
        .join(Order, Order.id == Payment.order_id)
        .options(selectinload(Payment.order))
        .where(
            Payment.id == payment_id,
            Order.customer_id == customer.id
        )
    )

    payment = result.scalar_one_or_none()

    if not payment:
        raise NotFoundError("Payment not found")

    return PaymentRead.model_validate(payment)



# LIST PAYMENTS (CONSISTENT RESPONSE)
# =========================

async def get_my_payments(user_id: int, db: AsyncSession) -> list[PaymentRead]:

    customer = await _get_customer(user_id, db)

    result = await db.execute(
        select(Payment)
        .join(Order, Order.id == Payment.order_id)
        .where(Order.customer_id == customer.id)
    )

    payments = result.scalars().all()

    return [PaymentRead.model_validate(p) for p in payments]