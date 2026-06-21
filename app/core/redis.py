import redis.asyncio as redis
from decouple import config


REDIS_URL = config(
    "REDIS_URL",
    default="redis://localhost:6379"
)


redis_client = redis.from_url(
    REDIS_URL,
    decode_responses=True
)


# SET
# =========================

async def set_key(
    key: str,
    value: str,
    expire: int | None = None
):

    await redis_client.set(
        key,
        value,
        ex=expire
    )

# GET
# =========================

async def get_key(
    key: str
):

    return await redis_client.get(key)

# DELETE
# =========================

async def delete_key(
    key: str
):

    await redis_client.delete(key)


# EXISTS
# =========================

async def exists_key(
    key: str
):

    return await redis_client.exists(key)