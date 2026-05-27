"""
Notice & NoticeRead models — CMS content management with read receipts.
"""

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class Notice(Base):
    """
    A CMS notice published by an Admin, targeting specific roles or depots.
    Content can be markdown or rich text.
    """

    __tablename__ = "notice"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    target_role: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True,
        doc="If set, only users with this role see the notice."
    )
    target_depot_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("depot.id"), nullable=True,
        doc="If set, only users at this depot see the notice."
    )
    created_by: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )

    # ── Relationships ──────────────────────────────────────────
    author: Mapped["User"] = relationship(foreign_keys=[created_by])
    reads: Mapped[List["NoticeRead"]] = relationship(back_populates="notice")

    def __repr__(self) -> str:
        return f"<Notice #{self.id} — {self.title[:40]}>"


class NoticeRead(Base):
    """Tracks which users have read which notices (read receipts)."""

    __tablename__ = "notice_read"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    notice_id: Mapped[int] = mapped_column(ForeignKey("notice.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    read_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )

    # ── Relationships ──────────────────────────────────────────
    notice: Mapped["Notice"] = relationship(back_populates="reads")
    user: Mapped["User"] = relationship(back_populates="notice_reads")

    def __repr__(self) -> str:
        return f"<NoticeRead notice={self.notice_id} user={self.user_id}>"
