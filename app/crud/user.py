
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timedelta, timezone

from fastapi import Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.models.models import User
from app.schemas.user import (
    UserCreate,
    UserLogin,
    RefreshTokenRequest,
)

from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    generate_refresh_token,
    hash_refresh_token,
    get_user_by_refresh_token,
)

from app.exceptions import (
    ConflictError,
    MANY_REQUESTS,
    InvalidCredentials,
    FORBIDDEN,
    InternalServerError,
)
from app.core.logger import logger
from app.auth import ACCESS_TOKEN_EXPIRE_MINUTES
from app.rate_limit import is_rate_limited



MAX_FAILED_ATTEMPTS = 5
LOCK_MINUTES = 15



# HELPERS
# =====================================

def get_now_utc():
    return datetime.now(timezone.utc)



# REGISTER
# =====================================

async def register(
    user: UserCreate,
    db: AsyncSession
):
    username = user.username.strip().lower()

    result = await db.execute(
        select(User).where(
            User.username == username
        )
    )

    if result.scalar_one_or_none():
        raise ConflictError("Username already exists")

    db_user = User(
        username=username,
        hashed_password=hash_password(
            user.password
        )
    )

    try:
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)

        access_token = create_access_token(
            subject=str(db_user.id)
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }

    except IntegrityError:
        await db.rollback()
        raise ConflictError("Registration failed due to data conflict")

    except SQLAlchemyError as e:

        await db.rollback()
        logger.exception(f"Registration failed") 
        raise InternalServerError("Login failed") from e

# LOGIN
# =====================================
# LOGIN
# =====================================

async def login(
    user_login: UserLogin,
    db: AsyncSession,
    request: Request
):
    ip = (
        request.client.host
        if request and request.client
        else "unknown"
    )

    if is_rate_limited(ip):
        raise MANY_REQUESTS("Too many login attempts. Please try again later.")

    username = (
        user_login.username.strip().lower()
    )

    result = await db.execute(
        select(User).where(
            User.username == username
        )
    )
    db_user = result.scalar_one_or_none()

    if not db_user:
        raise InvalidCredentials("Invalid Credentials")

    now = get_now_utc()

    if (
        db_user.locked_until
        and db_user.locked_until > now
    ):
        raise FORBIDDEN("Account is temporarily locked.")

    if not verify_password(
        user_login.password,
        db_user.hashed_password
    ):
        db_user.failed_login_attempts += 1
        db_user.last_failed_login_at = now

        if (
            db_user.failed_login_attempts >= MAX_FAILED_ATTEMPTS
        ):
            db_user.locked_until = (now + timedelta(minutes=LOCK_MINUTES))
            db_user.failed_login_attempts = 0 

      
        try:
            await db.commit()
            await db.refresh(db_user) 
        except SQLAlchemyError as e:
            await db.rollback()
            logger.exception(f"Login attempt commit failed") 
            raise InternalServerError("Login process failed") from e

        raise InvalidCredentials("Invalid credentials") 

    db_user.failed_login_attempts = 0
    db_user.locked_until = None
    db_user.last_failed_login_at = None

    refresh_token = generate_refresh_token()
    db_user.refresh_token_hash = hash_refresh_token(refresh_token)
    db_user.refresh_token_expires_at = now + timedelta(days=1) 

    try:
        
        return {
            "access_token": create_access_token(
                subject=str(db_user.id)
            ),
            "token_type": "bearer",
            "refresh_token": refresh_token,
            "refresh_token_expires_at": db_user.refresh_token_expires_at
        }

    except SQLAlchemyError as e:
        await db.rollback()
        logger.exception(f"Login commit failed (after successful password verification)") 
        raise InternalServerError("Login failed") from e

# REFRESH TOKEN
# =====================================

async def refresh_access_token(
    refresh_token_request: RefreshTokenRequest,
    db: AsyncSession
):
    user = await get_user_by_refresh_token(
        db,
        refresh_token_request.refresh_token
    )

    now = get_now_utc()

    new_refresh_token = generate_refresh_token()
    user.refresh_token_hash = hash_refresh_token(new_refresh_token)
    user.refresh_token_expires_at = now + timedelta(days=1)

    try:
        await db.commit()

        return {
            "access_token": create_access_token(
                subject=str(user.id), 
                expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            ),
            "token_type": "bearer",
            "refresh_token": new_refresh_token,
            "refresh_token_expires_at": user.refresh_token_expires_at
        }

    except SQLAlchemyError as e:
        await db.rollback()
        logger.exception(f"Token refresh commit failed") 
        
        raise InternalServerError("Login failed") from e

# LOGOUT
# =====================================

async def logout(
    refresh_token_request: RefreshTokenRequest,
    db: AsyncSession
):
    user = await get_user_by_refresh_token(
        db, refresh_token_request.refresh_token
    )

    user.refresh_token_hash = None
    user.refresh_token_expires_at = None

    try:
        await db.commit()
        return {
            "detail": "Successfully logged out"
        }

    except SQLAlchemyError as e:
        await db.rollback()
        logger.exception(f"Logout commit failed")
        raise InternalServerError("Logout failed") from e