from fastapi import FastAPI

from app.core.exception_handler import global_exception_handler
from app.db.session import engine, Base

from app.models.models import User, Category, Product, Address, Customer, Order, OrderItem, Payment

from app.routers import (
    user,
    category,
    product,
    address,
    customer,
    order,
    orderitem,
    payment,
)

app = FastAPI(
    title="Online Shop API",
    version="1.0.0"
)


# EXCEPTION HANDLER
# =========================
app.add_exception_handler(Exception, global_exception_handler)


# STARTUP: CREATE TABLES
# =========================
@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# ROUTERS
# =========================
app.include_router(user.router)
app.include_router(category.router)
app.include_router(product.router)
app.include_router(address.router)
app.include_router(customer.router)
app.include_router(order.router)
app.include_router(orderitem.router)
app.include_router(payment.router)
