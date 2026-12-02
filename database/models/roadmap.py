
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class Roadmap(Base):
    __tablename__ = "roadmaps"

    roadmap_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    domain: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    target_role: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    experience: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    duration_weeks: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    weekly_hours: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    version: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    weeks = relationship(
        "RoadmapWeek",
        back_populates="roadmap",
        cascade="all, delete-orphan",
        order_by="RoadmapWeek.week_number",
    )
