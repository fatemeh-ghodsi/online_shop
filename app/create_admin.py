import asyncio

from sqlalchemy import select
from decouple import config

from app.db.session import SessionLocal
from app.models.models import User
from app.auth import hash_password


async def create_admin():

    async with SessionLocal() as db:

        result = await db.execute(
            select(User).where(
                User.username == config("ADMIN_USERNAME")
            )
        )

        existing_admin = result.scalar_one_or_none()

        if existing_admin:
            print("Admin already exists")
            return

        admin = User(
            username=config("ADMIN_USERNAME"),
            hashed_password=hash_password(
                config("ADMIN_PASSWORD")
            ),
            role="admin"
        )

        db.add(admin)

        try:
            await db.commit()
            print("Admin created successfully")

        except Exception:
            await db.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(create_admin())