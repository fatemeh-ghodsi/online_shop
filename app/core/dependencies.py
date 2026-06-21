from fastapi import Depends
from app.models.models import User
from app.auth import get_current_user
from app.exceptions import FORBIDDEN


async def require_admin(
    user: User = Depends(get_current_user)
):
    if user.role != "admin":
        raise FORBIDDEN("Admin access required")

    return user