
from sqlalchemy import ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class Coaching(Base):
    __tablename__ = "coaching"

    coaching_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    answer_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("answers.answer_id"),
        unique=True,
        nullable=False,
    )

    performance_summary: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    topics_to_revise: Mapped[list] = mapped_column(JSON, nullable=False)
    recommended_actions: Mapped[list] = mapped_column(JSON, nullable=False)
    practice_questions: Mapped[list] = mapped_column(JSON, nullable=False)

    preparation_priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    motivational_feedback: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    answer = relationship(
        "Answer",
        back_populates="coaching",
    )
