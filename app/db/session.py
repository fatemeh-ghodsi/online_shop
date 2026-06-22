from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)
from sqlalchemy.orm import declarative_base

from decouple import config


DATABASE_URL = (
    f"postgresql+asyncpg://"
    f"{config('POSTGRES_USER')}:"
    f"{config('POSTGRES_PASSWORD')}@"
    f"{config('DB_HOST')}:"
    f"{config('DB_PORT')}/"
    f"{config('POSTGRES_DB')}"
)


engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)


SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


Base = declarative_base()


async def get_db():
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()

        except Exception:
            await session.rollback()
            raise