from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey,
    Numeric, Boolean, CheckConstraint, UniqueConstraint, Enum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base
from app.core.enums import OrderStatus



# USER
# =========================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    refresh_token_hash = Column(String, nullable=True)
    refresh_token_expires_at = Column(DateTime, nullable=True)
    role = Column(String, default="user", nullable=False)

    failed_login_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime, nullable=True)
    last_failed_login_at = Column(DateTime, nullable=True)

    customer = relationship(
        "Customer",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="selectin"
    )


# CUSTOMER
# =========================
class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    family = Column(String, nullable=False)
    phone_number = Column(String, nullable=True)

    created_at = Column(DateTime, server_default=func.now())

    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)

    user = relationship("User", back_populates="customer", lazy="selectin")

    orders = relationship(
        "Order",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="selectin"
    )

    addresses = relationship(
        "Address",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    


# CATEGORY
# =========================
class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)

    parent_id = Column(Integer, ForeignKey("categories.id"), nullable=True, index=True)

    products = relationship("Product", back_populates="category", lazy="selectin")

    parent = relationship(
        "Category",
        remote_side=[id],
        backref="children",
        lazy="selectin"
    )


# PRODUCT
# =========================
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String, unique=True, index=True, nullable=False)

    price = Column(Numeric(10, 2), nullable=False)
    description = Column(String, nullable=True)

    stock_quantity = Column(Integer, default=0, nullable=False)
    image = Column(String, nullable=True)

    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)

    category = relationship("Category", back_populates="products", lazy="selectin")

    order_items = relationship("OrderItem", back_populates="product", lazy="selectin")


# ORDER
# =========================
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)

    order_date = Column(DateTime, server_default=func.now())

    total_amount = Column(Numeric(10, 2), default=0, nullable=False)

    status = Column(Enum(OrderStatus,name="orderstatus",native_enum=True,create_type=False),nullable=False)

    customer = relationship( "Customer",back_populates="orders",lazy="selectin")

    order_items = relationship( "OrderItem", back_populates="order",cascade="all, delete-orphan", lazy="selectin")

    payment = relationship(
        "Payment",
        back_populates="order",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="selectin"
    )

# ORDER ITEM
# =========================
class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)

    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)

    quantity = Column(Integer, nullable=False, default=1)

    unit_price = Column(Numeric(10, 2), nullable=False)

    order = relationship("Order", back_populates="order_items", lazy="selectin")

    product = relationship("Product", back_populates="order_items", lazy="selectin")

# PAYMENT
# =========================
class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)

    amount = Column(Numeric(10, 2), nullable=False)
    payment_method = Column(String, nullable=False)
    transaction_id = Column(String, nullable=True)
    status = Column(String, nullable=False)

    payment_date = Column(DateTime, server_default=func.now())

    authority = Column(String, unique=True, index=True, nullable=True)
    idempotency_key = Column(String(64), unique=True, index=True, nullable=True)

    order = relationship("Order", back_populates="payment", lazy="selectin")

# ADDRESS
# =========================
class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)

    address_line1 = Column(String, nullable=False)
    address_line2 = Column(String, nullable=True)

    city = Column(String, nullable=False)
    province = Column(String, nullable=False)

    postal_code = Column(String, nullable=False)

    is_default = Column(Boolean, default=False, nullable=False)

    customer = relationship("Customer", back_populates="addresses")