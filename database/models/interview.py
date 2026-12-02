
from datetime import datetime, timezone

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class Interview(Base):
    __tablename__ = "interviews"

    interview_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    domain: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    experience: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="in_progress",
        nullable=False,
    )

    current_question: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    answers = relationship(
        "Answer",
        back_populates="interview",
        cascade="all, delete-orphan",
        order_by="Answer.created_at",
    )
