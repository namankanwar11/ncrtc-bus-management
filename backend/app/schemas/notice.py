"""CMS schemas — notices and read receipts."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class NoticeCreate(BaseModel):
    title: str
    body: str
    target_role: Optional[str] = None
    target_depot_id: Optional[int] = None


class NoticeOut(BaseModel):
    id: int
    title: str
    body: str
    target_role: Optional[str] = None
    target_depot_id: Optional[int] = None
    created_by: int
    created_at: datetime
    author_name: Optional[str] = None
    read_count: int = 0
    total_target: int = 0
    model_config = {"from_attributes": True}


class NoticeReadOut(BaseModel):
    user_id: int
    user_name: str
    read_at: datetime


class NoticeDetail(BaseModel):
    """Full notice detail with read receipt list."""
    notice: NoticeOut
    reads: List[NoticeReadOut] = []
    unread_users: List[str] = []
