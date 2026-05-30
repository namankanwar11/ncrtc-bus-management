"""
RBAC — Role-Based Access Control decorator for FastAPI endpoints.

Usage
-----
    from app.core.rbac import require_roles
    from app.models.user import UserRole

    @router.get("/admin-only")
    async def admin_view(user=Depends(require_roles(UserRole.ADMIN))):
        ...
"""

from typing import List

from fastapi import Depends, HTTPException, status

from app.api.deps import get_current_user
from app.models.user import User, UserRole


def require_roles(*allowed: UserRole):
    """
    Returns a FastAPI dependency that checks if the authenticated
    user has one of the allowed roles.

    Raises 403 Forbidden if the user's role is not in the list.
    """

    async def _check(current_user: User = Depends(get_current_user)) -> User:
        # Get string value robustly, handling both native strings and Enum objects
        role_val = getattr(current_user.role, "value", current_user.role)
        user_role_str = str(role_val).upper().replace("USERROLE.", "")
        allowed_strs = [r.value.upper() for r in allowed]
        
        if user_role_str not in allowed_strs:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user_role_str}' is not authorized. Required: {allowed_strs}",
            )
        return current_user

    return _check
