
from sqlalchemy import ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class Evaluation(Base):
    __tablename__ = "evaluations"

    evaluation_id: Mapped[int] = mapped_column(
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

    score: Mapped[int] = mapped_column(Integer, nullable=False)
    technical_accuracy: Mapped[int] = mapped_column(Integer, nullable=False)
    explanation_quality: Mapped[int] = mapped_column(Integer, nullable=False)

    strengths: Mapped[list] = mapped_column(JSON, nullable=False)
    weaknesses: Mapped[list] = mapped_column(JSON, nullable=False)
    improvement_suggestions: Mapped[list] = mapped_column(JSON, nullable=False)

    overall_feedback: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    provider: Mapped[str | None] = mapped_column(String(50))
    model: Mapped[str | None] = mapped_column(String(100))
    fallback_used: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
    )
    latency_seconds: Mapped[float | None] = mapped_column()

    answer = relationship(
        "Answer",
        back_populates="evaluation",
    )
