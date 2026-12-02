
from sqlalchemy import ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class RoadmapWeek(Base):
    __tablename__ = "roadmap_weeks"

    week_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    roadmap_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("roadmaps.roadmap_id"),
        nullable=False,
        index=True,
    )

    week_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    goal: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    topics: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    learning_activities: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    practice_tasks: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    checkpoint: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="not_started",
        nullable=False,
    )

    roadmap = relationship(
        "Roadmap",
        back_populates="weeks",
    )
