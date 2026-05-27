"""
CMS endpoints — Module 4: notice publishing and read receipts.
"""

from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.rbac import require_roles
from app.database import get_db
from app.models import Notice, NoticeRead, User, UserRole
from app.schemas.notice import (
    NoticeCreate, NoticeDetail, NoticeOut, NoticeReadOut,
)

router = APIRouter(prefix="/notices", tags=["cms"])


@router.get("/", response_model=List[NoticeOut])
async def list_notices(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List notices visible to the current user.
    Filters by target_role and target_depot_id.
    """
    query = select(Notice)

    # Non-admins only see notices targeted to them
    if current_user.role != UserRole.ADMIN:
        query = query.where(
            (Notice.target_role == None) | (Notice.target_role == current_user.role.value)  # noqa: E711
        ).where(
            (Notice.target_depot_id == None) | (Notice.target_depot_id == current_user.depot_id)  # noqa: E711
        )

    query = query.order_by(Notice.created_at.desc())
    result = await db.execute(query)
    notices = result.scalars().all()

    out = []
    for n in notices:
        # Count reads
        read_count_q = await db.execute(
            select(func.count()).where(NoticeRead.notice_id == n.id)
        )
        read_count = read_count_q.scalar() or 0

        out.append(NoticeOut(
            id=n.id, title=n.title, body=n.body,
            target_role=n.target_role,
            target_depot_id=n.target_depot_id,
            created_by=n.created_by,
            created_at=n.created_at,
            read_count=read_count,
        ))
    return out


@router.get("/unread", response_model=List[NoticeOut])
async def get_unread_notices(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get notices the current user has NOT read yet."""
    # Get IDs of notices already read
    read_ids_q = await db.execute(
        select(NoticeRead.notice_id).where(NoticeRead.user_id == current_user.id)
    )
    read_ids = {r for r in read_ids_q.scalars().all()}

    query = select(Notice).where(
        (Notice.target_role == None) | (Notice.target_role == current_user.role.value)  # noqa: E711
    ).where(
        (Notice.target_depot_id == None) | (Notice.target_depot_id == current_user.depot_id)  # noqa: E711
    ).order_by(Notice.created_at.desc())

    result = await db.execute(query)
    notices = [n for n in result.scalars().all() if n.id not in read_ids]

    return [
        NoticeOut(
            id=n.id, title=n.title, body=n.body,
            target_role=n.target_role,
            target_depot_id=n.target_depot_id,
            created_by=n.created_by,
            created_at=n.created_at,
        )
        for n in notices
    ]


@router.post("/", response_model=NoticeOut, status_code=201)
async def create_notice(
    data: NoticeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Admin publishes a new notice, optionally targeting a role or depot."""
    notice = Notice(
        title=data.title,
        body=data.body,
        target_role=data.target_role,
        target_depot_id=data.target_depot_id,
        created_by=current_user.id,
    )
    db.add(notice)
    await db.flush()
    return NoticeOut(
        id=notice.id, title=notice.title, body=notice.body,
        target_role=notice.target_role,
        target_depot_id=notice.target_depot_id,
        created_by=notice.created_by,
        created_at=notice.created_at,
    )


@router.post("/{notice_id}/read")
async def mark_notice_read(
    notice_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark a notice as read by the current user."""
    notice = await db.get(Notice, notice_id)
    if not notice:
        raise HTTPException(404, "Notice not found")

    # Check if already read
    existing = await db.execute(
        select(NoticeRead).where(
            NoticeRead.notice_id == notice_id,
            NoticeRead.user_id == current_user.id,
        )
    )
    if existing.scalar_one_or_none():
        return {"detail": "Already marked as read"}

    read = NoticeRead(
        notice_id=notice_id,
        user_id=current_user.id,
    )
    db.add(read)
    await db.flush()
    return {"detail": "Marked as read"}


@router.get("/{notice_id}/receipts", response_model=NoticeDetail)
async def get_notice_receipts(
    notice_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Admin view: who has and hasn't read a notice."""
    notice = await db.get(Notice, notice_id)
    if not notice:
        raise HTTPException(404, "Notice not found")

    # Get reads
    reads_q = await db.execute(
        select(NoticeRead, User)
        .join(User, NoticeRead.user_id == User.id)
        .where(NoticeRead.notice_id == notice_id)
    )
    reads = [
        NoticeReadOut(user_id=nr.user_id, user_name=u.full_name, read_at=nr.read_at)
        for nr, u in reads_q.all()
    ]
    read_user_ids = {r.user_id for r in reads}

    # Get targeted users who haven't read
    user_query = select(User)
    if notice.target_role:
        user_query = user_query.where(User.role == notice.target_role)
    if notice.target_depot_id:
        user_query = user_query.where(User.depot_id == notice.target_depot_id)

    all_users = await db.execute(user_query)
    unread = [u.full_name for u in all_users.scalars().all() if u.id not in read_user_ids]

    notice_out = NoticeOut(
        id=notice.id, title=notice.title, body=notice.body,
        target_role=notice.target_role,
        target_depot_id=notice.target_depot_id,
        created_by=notice.created_by,
        created_at=notice.created_at,
        read_count=len(reads),
        total_target=len(reads) + len(unread),
    )

    return NoticeDetail(notice=notice_out, reads=reads, unread_users=unread)
