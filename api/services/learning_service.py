
from fastapi import HTTPException

from src.orchestrator import InterviewOrchestrator

from database.repositories.learning_repository import LearningRepository
from database.repositories.roadmap_repository import RoadmapRepository


class LearningService:
    """Manages roadmap-linked Guided Learning sessions."""

    def __init__(self):
        self.repository = LearningRepository()
        self.roadmap_repository = RoadmapRepository()

    # -------------------------------------------------
    # START LEARNING SESSION
    # -------------------------------------------------

    def start_learning_session(
        self,
        roadmap_id: str,
        week_id: str,
        topic_id: str,
        topic_name: str,
    ):
        roadmap = self.roadmap_repository.get_roadmap(roadmap_id)

        if roadmap is None:
            raise HTTPException(
                status_code=404,
                detail="Preparation roadmap not found.",
            )

        week = next(
            (item for item in roadmap.weeks if item.week_id == week_id),
            None,
        )

        if week is None:
            raise HTTPException(
                status_code=404,
                detail="Selected week does not belong to this roadmap.",
            )

        if topic_name not in (week.topics or []):
            raise HTTPException(
                status_code=400,
                detail="Selected topic does not belong to this roadmap week.",
            )


        # Check for an existing active learning session
        existing_session = self.repository.get_active_learning_session(
            roadmap_id=roadmap_id,
            week_id=week_id,
            topic_id=topic_id,
        )

        if existing_session is not None:
            return self._serialize_session(existing_session)

        # Create a new session only when no active session exists
        session_id = self.repository.create_learning_session(
            roadmap_id=roadmap_id,
            week_id=week_id,
            topic_id=topic_id,
            topic_name=topic_name,
        )

        session = self.repository.get_learning_session(session_id)

        return self._serialize_session(session)


        session = self.repository.get_learning_session(session_id)

        return self._serialize_session(session)

    # -------------------------------------------------
    # GENERATE LESSONS
    # -------------------------------------------------

    async def generate_lessons(self, session_id: str):
        session = self.repository.get_learning_session(session_id)

        if session is None:
            raise HTTPException(
                status_code=404,
                detail="Learning session not found.",
            )

        if session.lessons:
            raise HTTPException(
                status_code=409,
                detail="Lessons have already been generated.",
            )

        roadmap = self.roadmap_repository.get_roadmap(
            session.roadmap_id
        )

        if roadmap is None:
            raise HTTPException(
                status_code=404,
                detail="Associated roadmap not found.",
            )

        orchestrator = InterviewOrchestrator()

        try:
            lesson_plan = await orchestrator.generate_learning_lesson(
                domain=roadmap.domain,
                target_role=roadmap.target_role,
                experience=roadmap.experience,
                topic_name=session.topic_name,
            )

            lessons = [
                lesson.model_dump()
                for lesson in lesson_plan.lessons
            ]

            count = self.repository.save_lessons(
                session_id=session_id,
                lessons=lessons,
            )

            return {
                "session_id": session_id,
                "topic_name": session.topic_name,
                "lessons_generated": count,
                "lessons": self.get_learning_session(session_id)["lessons"],
            }

        except HTTPException:
            raise

        except Exception as error:
            raise HTTPException(
                status_code=502,
                detail=f"Lesson generation failed: {error}",
            ) from error

        finally:
            await orchestrator.close()

    # -------------------------------------------------
    # GET LEARNING SESSION
    # -------------------------------------------------

    def get_learning_session(self, session_id: str):
        session = self.repository.get_learning_session(session_id)

        if session is None:
            raise HTTPException(
                status_code=404,
                detail="Learning session not found.",
            )

        return self._serialize_session(session)

    # -------------------------------------------------
    # SUBMIT PRACTICE ANSWER
    # -------------------------------------------------

    async def submit_practice_answer(
        self,
        session_id: str,
        lesson_id: str,
        question_index: int,
        learner_answer: str,
    ):
        session = self.repository.get_learning_session(session_id)

        if session is None:
            raise HTTPException(
                status_code=404,
                detail="Learning session not found.",
            )

        lesson = next(
            (
                item for item in session.lessons
                if item.lesson_id == lesson_id
            ),
            None,
        )

        if lesson is None:
            raise HTTPException(
                status_code=404,
                detail="Lesson not found in this learning session.",
            )

        if lesson.status == "completed":
            raise HTTPException(
                status_code=409,
                detail="This lesson has already been completed.",
            )

        questions = lesson.practice_questions or []

        if question_index >= len(questions):
            raise HTTPException(
                status_code=404,
                detail="Practice question not found.",
            )

        question_data = questions[question_index]

        if not learner_answer.strip():
            raise HTTPException(
                status_code=400,
                detail="Answer cannot be empty.",
            )

        orchestrator = InterviewOrchestrator()

        try:
            assessment = await orchestrator.assess_learning_answer(
                topic_name=session.topic_name,
                question=question_data["question"],
                expected_answer=question_data["expected_answer"],
                learner_answer=learner_answer.strip(),
            )

            attempt_id = self.repository.save_attempt(
                lesson_id=lesson_id,
                question=question_data["question"],
                expected_answer=question_data["expected_answer"],
                learner_answer=learner_answer.strip(),
                assessment=assessment.model_dump(),
            )

            return {
                "attempt_id": attempt_id,
                "lesson_id": lesson_id,
                "question": question_data["question"],
                "learner_answer": learner_answer.strip(),
                "score": assessment.score,
                "feedback": assessment.feedback,
                "strengths": assessment.strengths,
                "improvement_areas": assessment.improvement_areas,
            }

        except HTTPException:
            raise

        except Exception as error:
            raise HTTPException(
                status_code=502,
                detail=f"Answer assessment failed: {error}",
            ) from error

        finally:
            await orchestrator.close()

    # -------------------------------------------------
    # UPDATE LESSON STATUS
    # -------------------------------------------------

    def update_lesson_status(
        self,
        lesson_id: str,
        status: str,
    ):
        if status not in {
            "not_started",
            "in_progress",
            "completed",
        }:
            raise HTTPException(
                status_code=400,
                detail="Invalid lesson status.",
            )

        updated = self.repository.update_lesson_status(
            lesson_id=lesson_id,
            status=status,
        )

        if not updated:
            raise HTTPException(
                status_code=404,
                detail="Learning lesson not found.",
            )

        return {
            "lesson_id": lesson_id,
            "status": status,
            "message": "Lesson status updated successfully.",
        }

    # -------------------------------------------------
    # COMPLETE LEARNING SESSION
    # -------------------------------------------------

    def complete_learning_session(self, session_id: str):
        session = self.repository.get_learning_session(session_id)

        if session is None:
            raise HTTPException(
                status_code=404,
                detail="Learning session not found.",
            )

        if not session.lessons:
            raise HTTPException(
                status_code=400,
                detail="Generate lessons before completing the session.",
            )

        if any(lesson.status != "completed" for lesson in session.lessons):
            raise HTTPException(
                status_code=400,
                detail="Complete all lessons before completing this session.",
            )

        updated = self.repository.update_session_status(
            session_id=session_id,
            status="completed",
        )

        if not updated:
            raise HTTPException(
                status_code=409,
                detail="Unable to complete learning session.",
            )

        return {
            "session_id": session_id,
            "status": "completed",
            "message": "Learning session completed successfully.",
        }




    # -------------------------------------------------
    # GET TOPIC PROGRESS
    # -------------------------------------------------

    def get_topic_progress(
        self,
        roadmap_id: str,
        week_id: str,
        topic_id: str,
    ):
        progress = self.repository.get_topic_progress(
            roadmap_id=roadmap_id,
            week_id=week_id,
            topic_id=topic_id,
        )

        if progress is None:
            raise HTTPException(
                status_code=404,
                detail="Topic progress not found.",
            )

        return {
            "roadmap_id": progress.roadmap_id,
            "week_id": progress.week_id,
            "topic_id": progress.topic_id,
            "topic_name": progress.topic_name,
            "status": progress.status,
            "lessons_completed": progress.lessons_completed,
            "total_lessons": progress.total_lessons,
            "latest_score": progress.latest_score,
        }


    # -------------------------------------------------
    # SERIALIZATION
    # -------------------------------------------------


    @staticmethod
    def _serialize_session(session):
        return {
            "session_id": session.session_id,
            "roadmap_id": session.roadmap_id,
            "week_id": session.week_id,
            "topic_id": session.topic_id,
            "topic_name": session.topic_name,
            "status": session.status,
            "created_at": session.created_at.isoformat(),
            "completed_at": (
                session.completed_at.isoformat()
                if session.completed_at else None
            ),
            "lessons": [
                {
                    "lesson_id": lesson.lesson_id,
                    "lesson_number": lesson.lesson_number,
                    "title": lesson.title,
                    "objective": lesson.objective,
                    "explanation": lesson.explanation,
                    "key_concepts": lesson.key_concepts,
                    "examples": lesson.examples,
                    "key_takeaways": lesson.key_takeaways,
                    "practice_questions": [
                        {
                            "question": question["question"],
                            "hint": question["hint"],
                        }
                        for question in (lesson.practice_questions or [])
                    ],
                    "status": lesson.status,

                    # Previously saved assessment attempts
                    "attempts": [
                        {
                        "attempt_id": attempt.attempt_id,
                        "lesson_id": attempt.lesson_id,
                        "question": attempt.question,
                        "learner_answer": attempt.learner_answer,
                        "score": attempt.score,
                        "feedback": attempt.feedback,
                        "strengths": attempt.strengths,
                        "improvement_areas": attempt.improvement_areas,
                        "created_at": attempt.created_at.isoformat(),
                    }
                        for attempt in sorted(
                            lesson.attempts,
                            key=lambda item: item.attempt_id
                        )
                    ],
                }
                for lesson in session.lessons
            ],
        }
