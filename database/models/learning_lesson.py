
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class LearningLesson(Base):
    __tablename__ = "learning_lessons"

    lesson_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("learning_sessions.session_id"),
        nullable=False,
        index=True,
    )

    lesson_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    objective: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    explanation: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    key_concepts: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    examples: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    key_takeaways: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    practice_questions: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="not_started",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    session = relationship(
        "LearningSession",
        back_populates="lessons",
    )

    attempts = relationship(
        "LearningAttempt",
        back_populates="lesson",
        cascade="all, delete-orphan",
        order_by="LearningAttempt.created_at",
    )
