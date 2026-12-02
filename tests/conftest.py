
import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.services import interview_service
from src.schemas import (
    InterviewEvaluation,
    InterviewCoachFeedback,
    ProviderResult,
)


class FakeOrchestrator:
    """Mock orchestrator that performs no real AI inference."""

    async def start_interview(self, experience, domain):
        return "What is HashMap in Java?"

    async def continue_interview(self, candidate_answer):
        return "How does ConcurrentHashMap work?"

    async def evaluate_answer_with_metadata(self, question, candidate_answer):
        evaluation = InterviewEvaluation(
            score=8,
            technical_accuracy=9,
            explanation_quality=8,
            strengths=["Correct explanation"],
            weaknesses=["Needs more examples"],
            improvement_suggestions=["Add a practical example"],
            overall_feedback="Good answer.",
        )

        return ProviderResult(
            provider="ollama",
            model="qwen3:8b",
            fallback_used=False,
            latency_seconds=0.1,
            evaluation=evaluation,
        )

    async def generate_coaching(
        self, question, candidate_answer, evaluation
    ):
        return InterviewCoachFeedback(
            performance_summary="Good technical understanding.",
            topics_to_revise=["Java Collections"],
            recommended_actions=["Practise HashMap problems"],
            practice_questions=["Explain HashMap internals."],
            preparation_priority="Medium",
            motivational_feedback="Keep practising.",
        )

    async def close(self):
        pass


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        interview_service,
        "InterviewOrchestrator",
        FakeOrchestrator,
    )

    with TestClient(app) as test_client:
        yield test_client
