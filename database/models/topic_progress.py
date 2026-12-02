
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class TopicProgress(Base):
    __tablename__ = "topic_progress"

    progress_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    roadmap_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("roadmaps.roadmap_id"),
        nullable=False,
        index=True,
    )

    week_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("roadmap_weeks.week_id"),
        nullable=False,
        index=True,
    )

    topic_id: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    topic_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="not_started",
        nullable=False,
    )

    lessons_completed: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    total_lessons: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    latest_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    roadmap = relationship("Roadmap")
    roadmap_week = relationship("RoadmapWeek")
