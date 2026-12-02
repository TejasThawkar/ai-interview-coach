
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database import repositories
from database.repositories.interview_repository import InterviewRepository
from api.services import interview_service
from src.schemas import (
    InterviewEvaluation,
    InterviewCoachFeedback,
    ProviderResult,
)


class FakeOrchestrator:
    async def start_interview(self, experience, domain):
        return "Explain HashMap in Java."

    async def continue_interview(self, candidate_answer):
        return "How does HashMap handle collisions?"

    async def evaluate_answer_with_metadata(self, question, candidate_answer):
        evaluation = InterviewEvaluation(
            score=8,
            technical_accuracy=9,
            explanation_quality=8,
            strengths=["Correct explanation"],
            weaknesses=["Needs more detail"],
            improvement_suggestions=["Explain collision handling"],
            overall_feedback="Good answer.",
        )

        return ProviderResult(
            provider="ollama",
            model="qwen3:8b",
            fallback_used=False,
            latency_seconds=0.1,
            evaluation=evaluation,
        )

    async def generate_coaching(self, question, candidate_answer, evaluation):
        return InterviewCoachFeedback(
            performance_summary="Good technical understanding.",
            topics_to_revise=["HashMap internals"],
            recommended_actions=["Practise coding problems"],
            practice_questions=["Explain hash collisions."],
            preparation_priority="Medium",
            motivational_feedback="Keep practising.",
        )

    async def close(self):
        pass


@pytest.mark.asyncio
async def test_history_survives_service_restart(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    test_session = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    repository = InterviewRepository()

    # Isolate the test from the project's real database.
    monkeypatch.setattr(
        repositories.interview_repository,
        "SessionLocal",
        test_session,
    )

    monkeypatch.setattr(
        interview_service,
        "InterviewRepository",
        lambda: repository,
    )

    monkeypatch.setattr(
        interview_service,
        "InterviewOrchestrator",
        FakeOrchestrator,
    )

    try:
        # First service instance.
        service_one = interview_service.InterviewService()

        started = await service_one.start_interview(
            experience="2 years",
            domain="Java Backend Developer",
        )

        interview_id = started["interview_id"]

        submitted = await service_one.submit_answer(
            interview_id=interview_id,
            candidate_answer="HashMap stores key-value pairs.",
        )

        answer_id = submitted["answer_id"]

        await service_one.evaluate_answer(
            interview_id=interview_id,
            answer_id=answer_id,
        )

        await service_one.generate_coaching(
            interview_id=interview_id,
            answer_id=answer_id,
        )

        await service_one.complete_interview(interview_id)

        await service_one.close()

        # Simulate a new application service instance.
        service_two = interview_service.InterviewService()

        history = service_two.get_interview_history(interview_id)

        assert history["interview_id"] == interview_id
        assert history["status"] == "completed"
        assert history["domain"] == "Java Backend Developer"
        assert history["experience"] == "2 years"
        assert len(history["answer_history"]) == 1

        saved_answer = history["answer_history"][0]

        assert saved_answer["answer_id"] == answer_id
        assert saved_answer["evaluation"]["score"] == 8
        assert saved_answer["coaching"]["preparation_priority"] == "Medium"

        await service_two.close()

    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
