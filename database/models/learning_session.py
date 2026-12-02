
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class LearningSession(Base):
    __tablename__ = "learning_sessions"

    session_id: Mapped[str] = mapped_column(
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
        default="in_progress",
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

    roadmap = relationship("Roadmap")
    roadmap_week = relationship("RoadmapWeek")

    lessons = relationship(
        "LearningLesson",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="LearningLesson.created_at",
    )
