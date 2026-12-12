from fastapi import HTTPException
from fastapi.params import Depends #нужно, чтобы перед одной функцией сначала выполнили другую

from app.auth import get_current_user
from app.models.users import Users

ROLE_LEVELS = {"user": 1, "moderator": 2, "admin": 3}

#проверка авторизации
def require_user(user: Users | None = Depends(get_current_user)) -> Users:
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user

#проверка конкретной роли
def require_role(min_role):
    def checker(user: Users = Depends(require_user)) -> Users:
        if ROLE_LEVELS.get(user.role, 0) < ROLE_LEVELS.get(min_role, 999):
            raise HTTPException(
                status_code=403,
                detail={"message": f"Forbidden. Require {min_role} role", "needed_role": min_role}
            )
        return user
    return checker


