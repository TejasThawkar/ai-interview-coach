
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class LearningAttempt(Base):
    __tablename__ = "learning_attempts"

    attempt_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    lesson_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("learning_lessons.lesson_id"),
        nullable=False,
        index=True,
    )

    question: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    expected_answer: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    learner_answer: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    feedback: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    strengths: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    improvement_areas: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    lesson = relationship(
        "LearningLesson",
        back_populates="attempts",
    )
