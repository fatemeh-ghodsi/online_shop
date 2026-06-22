from fastapi import (
    APIRouter,
    Depends,
    status,
    Request
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

from app.schemas.user import (
    Token,
    UserCreate,
    UserLogin,
    RefreshTokenRequest
)

from app.crud.user import (
    register,
    login,
    refresh_access_token,
    logout
)
from fastapi.security import OAuth2PasswordRequestForm



router = APIRouter(prefix="/auth", tags=["auth"])

#create user
#======================

@router.post( "/register",  response_model=Token, status_code=status.HTTP_201_CREATED)

async def register_router(user: UserCreate, db: AsyncSession = Depends(get_db)):
    return await register(user=user, db=db)


@router.post("/login", response_model=Token)
async def login_router(
    form_data: OAuth2PasswordRequestForm = Depends(),
    request: Request = None,
    db: AsyncSession = Depends(get_db)
):

    user_login = UserLogin(
        username=form_data.username,
        password=form_data.password
    )

    return await login(
        user_login=user_login,
        request=request,
        db=db
    )
    
#refresh-token
#=====================
@router.post("/refresh-token", response_model=Token)
async def refresh_access_token_router(
    refresh_token_request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    return await refresh_access_token(refresh_token_request=refresh_token_request, db=db)

#logout
#========================
@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout_router(
    refresh_token_request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    return await logout(refresh_token_request=refresh_token_request, db=db)
