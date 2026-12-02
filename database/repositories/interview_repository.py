
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.connection import SessionLocal
from database.models import Interview, Answer, Evaluation, Coaching


class InterviewRepository:
    """Handles persistent database operations for interviews."""

    def create_interview(
        self,
        interview_id: str,
        domain: str,
        experience: str,
        first_question: str,
    ):
        with SessionLocal() as db:
            interview = Interview(
                interview_id=interview_id,
                domain=domain,
                experience=experience,
                status="in_progress",
                current_question=first_question,
            )

            db.add(interview)
            db.commit()
            db.refresh(interview)

            return interview

    def get_interview(self, interview_id: str):
        with SessionLocal() as db:
            statement = (
                select(Interview)
                .options(
                    selectinload(Interview.answers)
                    .selectinload(Answer.evaluation),
                    selectinload(Interview.answers)
                    .selectinload(Answer.coaching),
                )
                .where(Interview.interview_id == interview_id)
            )

            return db.scalars(statement).first()

    def update_current_question(
        self,
        interview_id: str,
        question: str,
    ):
        with SessionLocal() as db:
            interview = db.get(Interview, interview_id)

            if interview is None:
                return False

            interview.current_question = question
            db.commit()

            return True

    def create_answer(
        self,
        answer_id: str,
        interview_id: str,
        question: str,
        candidate_answer: str,
    ):
        with SessionLocal() as db:
            answer = Answer(
                answer_id=answer_id,
                interview_id=interview_id,
                question=question,
                candidate_answer=candidate_answer,
            )

            db.add(answer)
            db.commit()
            db.refresh(answer)

            return answer

    def get_answer(self, answer_id: str):
        with SessionLocal() as db:
            statement = (
                select(Answer)
                .options(
                    selectinload(Answer.evaluation),
                    selectinload(Answer.coaching),
                )
                .where(Answer.answer_id == answer_id)
            )

            return db.scalars(statement).first()

    def save_evaluation(
        self,
        answer_id: str,
        evaluation,
        provider: str,
        model: str,
        fallback_used: bool,
        latency_seconds: float,
    ):
        with SessionLocal() as db:
            answer = db.get(Answer, answer_id)

            if answer is None:
                return False

            if answer.evaluation is not None:
                return False

            record = Evaluation(
                answer_id=answer_id,
                score=evaluation.score,
                technical_accuracy=evaluation.technical_accuracy,
                explanation_quality=evaluation.explanation_quality,
                strengths=evaluation.strengths,
                weaknesses=evaluation.weaknesses,
                improvement_suggestions=evaluation.improvement_suggestions,
                overall_feedback=evaluation.overall_feedback,
                provider=provider,
                model=model,
                fallback_used=fallback_used,
                latency_seconds=latency_seconds,
            )

            db.add(record)
            db.commit()

            return True

    def save_coaching(self, answer_id: str, coaching):
        with SessionLocal() as db:
            answer = db.get(Answer, answer_id)

            if answer is None:
                return False

            if answer.coaching is not None:
                return False

            record = Coaching(
                answer_id=answer_id,
                performance_summary=coaching.performance_summary,
                topics_to_revise=coaching.topics_to_revise,
                recommended_actions=coaching.recommended_actions,
                practice_questions=coaching.practice_questions,
                preparation_priority=coaching.preparation_priority,
                motivational_feedback=coaching.motivational_feedback,
            )

            db.add(record)
            db.commit()

            return True

    def complete_interview(self, interview_id: str):
        from datetime import datetime, timezone

        with SessionLocal() as db:
            interview = db.get(Interview, interview_id)

            if interview is None:
                return False

            if interview.status == "completed":
                return False

            interview.status = "completed"
            interview.completed_at = datetime.now(timezone.utc)

            db.commit()

            return True


    def save_answer_and_update_question(
        self,
        answer_id: str,
        interview_id: str,
        question: str,
        candidate_answer: str,
        next_question: str,
    ):
        with SessionLocal() as db:
            try:
                interview = db.get(Interview, interview_id)

                if interview is None or interview.status != "in_progress":
                    return False

                answer = Answer(
                    answer_id=answer_id,
                    interview_id=interview_id,
                    question=question,
                    candidate_answer=candidate_answer,
                )

                db.add(answer)
                interview.current_question = next_question

                db.commit()
                return True

            except Exception:
                db.rollback()
                raise



    def get_all_interviews(self):
        """Return all interviews, newest first."""
        with SessionLocal() as db:
            statement = (
                select(Interview)
                .order_by(Interview.created_at.desc())
            )

            interviews = db.scalars(statement).all()

            return [
                {
                    "interview_id": interview.interview_id,
                    "domain": interview.domain,
                    "experience": interview.experience,
                    "status": interview.status,
                    "created_at": (
                        interview.created_at.isoformat()
                        if interview.created_at else None
                    ),
                    "completed_at": (
                        interview.completed_at.isoformat()
                        if interview.completed_at else None
                    ),
                }
                for interview in interviews
            ]



    def get_interview_evaluation_summary(self, interview_id: str):
        """Retrieve all saved evaluations for an interview."""

        with SessionLocal() as db:
            statement = (
                select(Interview)
                .options(
                    selectinload(Interview.answers)
                    .selectinload(Answer.evaluation)
                )
                .where(Interview.interview_id == interview_id)
            )

            interview = db.scalars(statement).first()

            if interview is None:
                return None

            evaluations = [
                answer.evaluation
                for answer in interview.answers
                if answer.evaluation is not None
            ]

            if not evaluations:
                return {
                    "interview_id": interview_id,
                    "total_questions": len(interview.answers),
                    "evaluated_questions": 0,
                    "overall_score": 0,
                    "technical_accuracy": 0,
                    "explanation_quality": 0,
                    "strengths": [],
                    "weaknesses": [],
                    "improvement_suggestions": [],
                }

            count = len(evaluations)

            return {
                "interview_id": interview_id,
                "total_questions": len(interview.answers),
                "evaluated_questions": count,
                "overall_score": round(
                    sum(item.score for item in evaluations) / count, 2
                ),
                "technical_accuracy": round(
                    sum(item.technical_accuracy for item in evaluations) / count, 2
                ),
                "explanation_quality": round(
                    sum(item.explanation_quality for item in evaluations) / count, 2
                ),
                "strengths": list(dict.fromkeys(
                    strength
                    for item in evaluations
                    for strength in item.strengths
                )),
                "weaknesses": list(dict.fromkeys(
                    weakness
                    for item in evaluations
                    for weakness in item.weaknesses
                )),
                "improvement_suggestions": list(dict.fromkeys(
                    suggestion
                    for item in evaluations
                    for suggestion in item.improvement_suggestions
                )),
            }
