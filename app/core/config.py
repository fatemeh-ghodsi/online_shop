import os
from decouple import AutoConfig

config = AutoConfig(search_path=".")


DB_HOST = config("DB_HOST")
DB_PORT = config("DB_PORT")
DB_USER = config("POSTGRES_USER")
DB_PASS = config("POSTGRES_PASSWORD")
DB_NAME = config("POSTGRES_DB")
ZARINPAL_GATEWAY_URL = config("ZARINPAL_GATEWAY_URL")

DATABASE_URL = (
    f"postgresql+asyncpg://{DB_USER}:"
    f"{DB_PASS}@"
    f"{DB_HOST}:"
    f"{DB_PORT}/"
    f"{DB_NAME}"
)