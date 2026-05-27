"""Auth schemas — login request/response and user info."""

from typing import Optional
from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    """Public user profile returned by /me and user listings."""
    id: int
    username: str
    full_name: str
    role: str
    depot_id: Optional[int] = None
    phone: Optional[str] = None

    model_config = {"from_attributes": True}
