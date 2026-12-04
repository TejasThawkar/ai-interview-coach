
from uuid import uuid4

from fastapi import HTTPException

from src.orchestrator import InterviewOrchestrator
from src.schemas import InterviewEvaluation

from database.repositories.interview_repository import InterviewRepository


class InterviewService:
    """
    Manages interview sessions.

    SQLite stores persistent interview data.
    Active ADK orchestrators remain in memory.
    """

    def __init__(self):

        self.repository = InterviewRepository()

        # Only active AI orchestrators are kept in memory.
        self.sessions = {}

    async def start_interview(self, experience: str, domain: str):
        interview_id = str(uuid4())
        orchestrator = InterviewOrchestrator()

        try:
            first_question = await orchestrator.start_interview(
                experience=experience,
                domain=domain,
            )

            self.repository.create_interview(
                interview_id=interview_id,
                domain=domain,
                experience=experience,
                first_question=first_question,
            )

            self.sessions[interview_id] = orchestrator

            return {
                "interview_id": interview_id,
                "question": first_question,
                "status": "started",
            }

        except Exception:
            await orchestrator.close()
            raise


    def _get_active_session(self, interview_id: str):
        interview = self.repository.get_interview(interview_id)

        if interview is None:
            raise HTTPException(
                status_code=404,
                detail="Interview session not found.",
            )

        if interview.status != "in_progress":
            raise HTTPException(
                status_code=400,
                detail="Interview is not active.",
            )

        orchestrator = self.sessions.get(interview_id)

        # Restore the orchestrator if the in-memory session is unavailable.
        if orchestrator is None:
            orchestrator = InterviewOrchestrator()

            try:
                saved_answers = [
                    {
                        "question": answer.question,
                        "candidate_answer": answer.candidate_answer,
                    }
                    for answer in interview.answers
                ]

                orchestrator.restore_interview(
                    domain=interview.domain,
                    experience=interview.experience,
                    answers=saved_answers,
                    current_question=interview.current_question,
                )

                self.sessions[interview_id] = orchestrator

            except Exception:
                self.sessions.pop(interview_id, None)
                raise

        return interview, orchestrator


    def _get_answer(self, interview_id: str, answer_id: str):
        answer = self.repository.get_answer(answer_id)

        if answer is None or answer.interview_id != interview_id:
            raise HTTPException(
                status_code=404,
                detail="Answer not found in this interview.",
            )

        return answer

    async def submit_answer(
        self,
        interview_id: str,
        candidate_answer: str,
    ):
        interview, orchestrator = self._get_active_session(interview_id)

        current_question = interview.current_question

        next_question = await orchestrator.continue_interview(
            candidate_answer=candidate_answer
        )

        answer_id = str(uuid4())

        saved = self.repository.save_answer_and_update_question(
             answer_id=answer_id,
                interview_id=interview_id,
                question=current_question,
                candidate_answer=candidate_answer,
                next_question=next_question,
        )

        if not saved:
            raise HTTPException(
                status_code=409,
                detail="Unable to save answer. Interview may no longer be active.",
            )

        return {
            "interview_id": interview_id,
            "answer_id": answer_id,
            "question": current_question,
            "candidate_answer": candidate_answer,
            "next_question": next_question,
            "status": "in_progress",
        }

    def _get_feedback_orchestrator(self, interview_id: str):
        """Return (interview, orchestrator, should_close) for active or completed interviews."""
        interview = self.repository.get_interview(interview_id)

        if interview is None:
            raise HTTPException(
                status_code=404,
                detail="Interview session not found.",
            )

        if interview.status == "in_progress":
            interview, orchestrator = self._get_active_session(interview_id)
            return interview, orchestrator, False

        orchestrator = self.sessions.get(interview_id)
        if orchestrator is not None:
            return interview, orchestrator, False

        return interview, InterviewOrchestrator(), True

    async def evaluate_answer(
        self,
        interview_id: str,
        answer_id: str,
    ):
        _, orchestrator, should_close = self._get_feedback_orchestrator(
            interview_id
        )

        try:
            answer = self._get_answer(interview_id, answer_id)

            if answer.evaluation is not None:
                raise HTTPException(
                    status_code=409,
                    detail="This answer has already been evaluated.",
                )

            result = await orchestrator.evaluate_answer_with_metadata(
                question=answer.question,
                candidate_answer=answer.candidate_answer,
            )

            saved = self.repository.save_evaluation(
                answer_id=answer_id,
                evaluation=result.evaluation,
                provider=result.provider,
                model=result.model,
                fallback_used=result.fallback_used,
                latency_seconds=result.latency_seconds,
            )

            if not saved:
                raise HTTPException(
                    status_code=409,
                    detail="Evaluation could not be saved.",
                )

            return result
        finally:
            if should_close:
                await orchestrator.close()

    async def generate_coaching(
        self,
        interview_id: str,
        answer_id: str,
    ):
        _, orchestrator, should_close = self._get_feedback_orchestrator(
            interview_id
        )

        try:
            answer = self._get_answer(interview_id, answer_id)

            if answer.evaluation is None:
                raise HTTPException(
                    status_code=400,
                    detail="Evaluate the answer before requesting coaching.",
                )

            if answer.coaching is not None:
                raise HTTPException(
                    status_code=409,
                    detail="Coaching has already been generated for this answer.",
                )

            evaluation = InterviewEvaluation(
                score=answer.evaluation.score,
                technical_accuracy=answer.evaluation.technical_accuracy,
                explanation_quality=answer.evaluation.explanation_quality,
                strengths=answer.evaluation.strengths,
                weaknesses=answer.evaluation.weaknesses,
                improvement_suggestions=answer.evaluation.improvement_suggestions,
                overall_feedback=answer.evaluation.overall_feedback,
            )

            result = await orchestrator.generate_coaching(
                question=answer.question,
                candidate_answer=answer.candidate_answer,
                evaluation=evaluation,
            )

            saved = self.repository.save_coaching(
                answer_id=answer_id,
                coaching=result,
            )

            if not saved:
                raise HTTPException(
                    status_code=409,
                    detail="Coaching could not be saved.",
                )

            return result
        finally:
            if should_close:
                await orchestrator.close()

    def get_interview_history(self, interview_id: str):
        interview = self.repository.get_interview(interview_id)

        if interview is None:
            raise HTTPException(
                status_code=404,
                detail="Interview session not found.",
            )

        answer_history = []

        for answer in interview.answers:
            evaluation = answer.evaluation
            coaching = answer.coaching

            answer_history.append({
                "answer_id": answer.answer_id,
                "question": answer.question,
                "candidate_answer": answer.candidate_answer,

                "evaluation": (
                    {
                        "score": evaluation.score,
                        "technical_accuracy": evaluation.technical_accuracy,
                        "explanation_quality": evaluation.explanation_quality,
                        "strengths": evaluation.strengths,
                        "weaknesses": evaluation.weaknesses,
                        "improvement_suggestions": (
                            evaluation.improvement_suggestions
                        ),
                        "overall_feedback": evaluation.overall_feedback,
                    }
                    if evaluation else None
                ),

                "coaching": (
                    {
                        "performance_summary": coaching.performance_summary,
                        "topics_to_revise": coaching.topics_to_revise,
                        "recommended_actions": coaching.recommended_actions,
                        "practice_questions": coaching.practice_questions,
                        "preparation_priority": coaching.preparation_priority,
                        "motivational_feedback": (
                            coaching.motivational_feedback
                        ),
                    }
                    if coaching else None
                ),
            })

        return {
            "interview_id": interview.interview_id,
            "domain": interview.domain,
            "experience": interview.experience,
            "status": interview.status,
            "current_question": interview.current_question,
            "answer_history": answer_history,
        }

    async def complete_interview(self, interview_id: str):
        interview = self.repository.get_interview(interview_id)

        if interview is None:
            raise HTTPException(
                status_code=404,
                detail="Interview session not found.",
            )

        if interview.status == "completed":
            raise HTTPException(
                status_code=409,
                detail="Interview is already completed.",
            )

        saved = self.repository.complete_interview(interview_id)

        if not saved:
            raise HTTPException(
                status_code=409,
                detail="Interview could not be completed.",
            )

        orchestrator = self.sessions.pop(interview_id, None)

        if orchestrator is not None:
            await orchestrator.close()

        return {
            "interview_id": interview_id,
            "status": "completed",
            "message": "Interview completed successfully.",
        }

    async def close(self):
        for orchestrator in self.sessions.values():
            await orchestrator.close()

        self.sessions.clear()


    def get_all_interviews(self):
        """Retrieve all saved interviews."""
        return self.repository.get_all_interviews()


    def get_interview_evaluation_summary(self, interview_id: str):
        """Get the overall performance summary for an interview."""

        interview = self.repository.get_interview(interview_id)

        if interview is None:
            raise HTTPException(
                status_code=404,
                detail="Interview session not found.",
            )

        return self.repository.get_interview_evaluation_summary(
            interview_id
        )
