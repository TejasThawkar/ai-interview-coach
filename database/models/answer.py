
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class Answer(Base):
    __tablename__ = "answers"

    answer_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    interview_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("interviews.interview_id"),
        nullable=False,
        index=True,
    )

    question: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    candidate_answer: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    evaluation = relationship(
        "Evaluation",
        back_populates="answer",
        uselist=False,
        cascade="all, delete-orphan",
    )

    coaching = relationship(
        "Coaching",
        back_populates="answer",
        uselist=False,
        cascade="all, delete-orphan",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    interview = relationship(
        "Interview",
        back_populates="answers",
    )
