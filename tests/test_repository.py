
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database.models import Interview, Answer, Evaluation, Coaching
from database.repositories import interview_repository
from database.repositories.interview_repository import InterviewRepository
from src.schemas import InterviewEvaluation, InterviewCoachFeedback


@pytest.fixture
def repository(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    monkeypatch.setattr(
        interview_repository,
        "SessionLocal",
        TestSessionLocal,
    )

    yield InterviewRepository()

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_interview_persistence(repository):
    interview_id = "test-interview-001"
    answer_id = "test-answer-001"

    repository.create_interview(
        interview_id=interview_id,
        domain="Java Backend Developer",
        experience="2 years",
        first_question="Explain HashMap in Java.",
    )

    saved = repository.save_answer_and_update_question(
        answer_id=answer_id,
        interview_id=interview_id,
        question="Explain HashMap in Java.",
        candidate_answer="HashMap stores key-value pairs.",
        next_question="How does HashMap handle collisions?",
    )

    assert saved is True

    evaluation = InterviewEvaluation(
        score=8,
        technical_accuracy=9,
        explanation_quality=8,
        strengths=["Correct explanation"],
        weaknesses=["Needs more detail"],
        improvement_suggestions=["Explain collision handling"],
        overall_feedback="Good answer.",
    )

    assert repository.save_evaluation(
        answer_id=answer_id,
        evaluation=evaluation,
        provider="ollama",
        model="qwen3:8b",
        fallback_used=False,
        latency_seconds=0.5,
    ) is True

    coaching = InterviewCoachFeedback(
        performance_summary="Good technical understanding.",
        topics_to_revise=["HashMap internals"],
        recommended_actions=["Practise coding problems"],
        practice_questions=["Explain hash collisions."],
        preparation_priority="Medium",
        motivational_feedback="Keep practising.",
    )

    assert repository.save_coaching(
        answer_id=answer_id,
        coaching=coaching,
    ) is True

    # Retrieve the interview and all related records.
    interview = repository.get_interview(interview_id)

    assert interview is not None
    assert interview.domain == "Java Backend Developer"
    assert interview.current_question == "How does HashMap handle collisions?"
    assert len(interview.answers) == 1

    answer = interview.answers[0]

    assert answer.candidate_answer == "HashMap stores key-value pairs."
    assert answer.evaluation.score == 8
    assert answer.evaluation.provider == "ollama"
    assert answer.coaching.preparation_priority == "Medium"

    # Verify duplicate protection.
    assert repository.save_evaluation(
        answer_id=answer_id,
        evaluation=evaluation,
        provider="ollama",
        model="qwen3:8b",
        fallback_used=False,
        latency_seconds=0.5,
    ) is False

    assert repository.save_coaching(
        answer_id=answer_id,
        coaching=coaching,
    ) is False

    # Verify interview completion.
    assert repository.complete_interview(interview_id) is True

    completed = repository.get_interview(interview_id)

    assert completed.status == "completed"
    assert completed.completed_at is not None
