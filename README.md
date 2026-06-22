# 🛒 Online Shop API

A production-style backend API for an online shopping platform built with **FastAPI**, **PostgreSQL**, **SQLAlchemy 2.0**, and **Alembic**.

This project demonstrates backend development practices including REST API design, authentication, async database operations, relational database modeling, and migration management.

---

# 🚀 Tech Stack

- Python 3.12
- FastAPI
- SQLAlchemy 2.0 (Async ORM)
- PostgreSQL
- Alembic
- Pydantic
- JWT Authentication
- Redis
- Docker & Docker Compose
- Uvicorn

---

# ✨ Features

## 🔐 Authentication

- User registration
- Login system
- Password hashing
- JWT authentication
- Refresh token support
- Role based access

---

## 👤 Users & Customers

- User management
- Customer profiles
- User-Customer relationship

---

## 🛍 Products & Categories

- Product management
- Category management
- Stock tracking
- Product pricing
- Category hierarchy support

---

## 📦 Orders

- Create orders
- Manage order items
- Order status workflow

Order statuses:

- Draft
- Pending
- Paid
- Shipped
- Delivered
- Cancelled

---

## 💳 Payments

- Payment records
- Transaction tracking
- Idempotency support

---

## 📍 Addresses

- Multiple customer addresses
- Default address support

---

# 🏗 Project Structure

```
online_shop/

├── app/
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── enums.py
│   │   ├── logger.py
│   │   ├── redis.py
│   │   └── exception_handler.py
│   │
│   ├── models/
│   ├── schemas/
│   ├── routers/
│   ├── crud/
│   └── main.py
│
├── alembic/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
├── .gitignore
└── .env.example
```

---

# ⚙️ Installation

## Clone repository

```bash
git clone https://github.com/yourusername/online_shop.git

cd online_shop
```

---

## Create virtual environment

```bash
python -m venv .venv
```

Activate:

Windows:

```bash
.venv\Scripts\activate
```

Linux / Mac:

```bash
source .venv/bin/activate
```

---

## Install dependencies

```bash
pip install -r requirements.txt
```

---

# 🔐 Environment Configuration

Create a local `.env` file:

Example:

```env
DB_HOST=localhost
DB_PORT=5432

POSTGRES_USER=postgres
POSTGRES_PASSWORD=password
POSTGRES_DB=online_shop

SECRET_KEY=your-secret-key
```

Sensitive files are excluded from repository:

```
.env
.env.dev
.env.docker
```

Use:

```
.env.example
```

as a template.

---

# 🐳 Docker Setup

Start database services:

```bash
docker compose up -d
```

Services:

- PostgreSQL
- Redis

---

# 🗄 Database Migration

Alembic manages database schema versions.

Run migrations:

```bash
alembic upgrade head
```

Create new migration:

```bash
alembic revision --autogenerate -m "migration message"
```

---

# ▶️ Run Application

Start FastAPI:

```bash
uvicorn app.main:app --reload
```

Server:

```
http://localhost:8000
```

---

# 📚 API Documentation

Swagger UI:

```
http://localhost:8000/docs
```

OpenAPI schema:

```
http://localhost:8000/openapi.json
```

---

# 📸 API Documentation Preview

## Authentication & Users

![Auth API](screenshots/swagger-auth.png)

---

## Products & Categories

![Shop API](screenshots/swagger-shop.png)

---

## Orders & Payments

![Orders API](screenshots/swagger-orders.png)

---

# 🧠 Database Design

Main entities:

```
User
 |
Customer
 |
 +---- Orders
 |        |
 |        +---- Order Items
 |
 +---- Addresses


Product
 |
Category


Order
 |
Payment
```

---

# 🔄 Development Workflow

1. Update SQLAlchemy models

2. Generate migration:

```bash
alembic revision --autogenerate -m "change"
```

3. Apply migration:

```bash
alembic upgrade head
```

---

# 🎯 Future Improvements

- Automated tests
- CI/CD pipeline
- Production Docker deployment
- Redis caching improvements
- Background workers
- Payment gateway integration

---

# 👩‍💻 Author

Backend Developer

Built with Python and FastAPI.