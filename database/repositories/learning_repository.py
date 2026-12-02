
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.connection import SessionLocal
from database.models import (
    LearningSession,
    LearningLesson,
    LearningAttempt,
    TopicProgress,
    RoadmapWeek,
)


class LearningRepository:
    """Handles persistent database operations for Guided Learning."""

    def create_learning_session(
        self,
        roadmap_id: str,
        week_id: str,
        topic_id: str,
        topic_name: str,
    ):
        with SessionLocal() as db:
            try:
                week = db.scalars(
                    select(RoadmapWeek).where(
                        RoadmapWeek.week_id == week_id,
                        RoadmapWeek.roadmap_id == roadmap_id,
                    )
                ).first()

                if week is None:
                    raise ValueError(
                        "The selected week does not belong to this roadmap."
                    )

                session_id = str(uuid.uuid4())

                learning_session = LearningSession(
                    session_id=session_id,
                    roadmap_id=roadmap_id,
                    week_id=week_id,
                    topic_id=topic_id,
                    topic_name=topic_name,
                    status="in_progress",
                )

                db.add(learning_session)

                progress = db.scalars(
                    select(TopicProgress).where(
                        TopicProgress.roadmap_id == roadmap_id,
                        TopicProgress.week_id == week_id,
                        TopicProgress.topic_id == topic_id,
                    )
                ).first()

                if progress is None:
                    progress = TopicProgress(
                        progress_id=str(uuid.uuid4()),
                        roadmap_id=roadmap_id,
                        week_id=week_id,
                        topic_id=topic_id,
                        topic_name=topic_name,
                        status="in_progress",
                    )
                    db.add(progress)
                else:
                    progress.status = "in_progress"

                db.commit()

                return session_id

            except Exception:
                db.rollback()
                raise

    def get_learning_session(self, session_id: str):
        with SessionLocal() as db:
            statement = (
                select(LearningSession)
                .options(
                    selectinload(LearningSession.lessons)
                    .selectinload(LearningLesson.attempts)
                )
                .where(LearningSession.session_id == session_id)
            )

            return db.scalars(statement).first()


    def get_active_learning_session(
        self,
        roadmap_id: str,
        week_id: str,
        topic_id: str,
    ):
        with SessionLocal() as db:
            statement = (
                select(LearningSession)
                .options(
                    selectinload(LearningSession.lessons)
                    .selectinload(LearningLesson.attempts)
                )
                .where(
                    LearningSession.roadmap_id == roadmap_id,
                    LearningSession.week_id == week_id,
                    LearningSession.topic_id == topic_id,
                    LearningSession.status == "in_progress",
                )
                .order_by(LearningSession.created_at.desc())
            )

            return db.scalars(statement).first()


    def save_lessons(
        self,
        session_id: str,
        lessons: list[dict],
    ):
        with SessionLocal() as db:
            try:
                learning_session = db.get(
                    LearningSession,
                    session_id,
                )

                if learning_session is None:
                    raise ValueError("Learning session not found.")

                existing_lessons = db.scalars(
                    select(LearningLesson).where(
                        LearningLesson.session_id == session_id
                    )
                ).all()

                if existing_lessons:
                    raise ValueError(
                        "Lessons have already been generated for this session."
                    )

                for index, lesson_data in enumerate(lessons, start=1):
                    lesson = LearningLesson(
                        lesson_id=str(uuid.uuid4()),
                        session_id=session_id,
                        lesson_number=index,
                        title=lesson_data["title"],
                        objective=lesson_data["objective"],
                        explanation=lesson_data["explanation"],
                        key_concepts=lesson_data["key_concepts"],
                        examples=lesson_data["examples"],
                        key_takeaways=lesson_data["key_takeaways"],
                        practice_questions=lesson_data["practice_questions"],
                        status="not_started",
                    )

                    db.add(lesson)

                progress = db.scalars(
                    select(TopicProgress).where(
                        TopicProgress.roadmap_id
                        == learning_session.roadmap_id,
                        TopicProgress.week_id
                        == learning_session.week_id,
                        TopicProgress.topic_id
                        == learning_session.topic_id,
                    )
                ).first()

                if progress is not None:
                    progress.total_lessons = len(lessons)
                    progress.status = "in_progress"

                db.commit()

                return len(lessons)

            except Exception:
                db.rollback()
                raise

    def get_lessons(self, session_id: str):
        with SessionLocal() as db:
            statement = (
                select(LearningLesson)
                .options(
                    selectinload(LearningLesson.attempts)
                )
                .where(
                    LearningLesson.session_id == session_id
                )
                .order_by(LearningLesson.lesson_number)
            )

            return db.scalars(statement).all()

    def save_attempt(
        self,
        lesson_id: str,
        question: str,
        expected_answer: str,
        learner_answer: str,
        assessment: dict,
    ):
        with SessionLocal() as db:
            try:
                lesson = db.get(LearningLesson, lesson_id)

                if lesson is None:
                    raise ValueError("Learning lesson not found.")

                attempt = LearningAttempt(
                    attempt_id=str(uuid.uuid4()),
                    lesson_id=lesson_id,
                    question=question,
                    expected_answer=expected_answer,
                    learner_answer=learner_answer,
                    score=assessment["score"],
                    feedback=assessment["feedback"],
                    strengths=assessment["strengths"],
                    improvement_areas=assessment["improvement_areas"],
                )

                db.add(attempt)

                session = db.get(
                    LearningSession,
                    lesson.session_id,
                )

                progress = db.scalars(
                    select(TopicProgress).where(
                        TopicProgress.roadmap_id == session.roadmap_id,
                        TopicProgress.week_id == session.week_id,
                        TopicProgress.topic_id == session.topic_id,
                    )
                ).first()

                if progress is not None:
                    progress.latest_score = assessment["score"]

                db.commit()

                return attempt.attempt_id

            except Exception:
                db.rollback()
                raise

    def update_lesson_status(
        self,
        lesson_id: str,
        status: str,
    ):
        with SessionLocal() as db:
            try:
                lesson = db.get(LearningLesson, lesson_id)

                if lesson is None:
                    return False

                lesson.status = status

                session = db.get(
                    LearningSession,
                    lesson.session_id,
                )

                progress = db.scalars(
                    select(TopicProgress).where(
                        TopicProgress.roadmap_id == session.roadmap_id,
                        TopicProgress.week_id == session.week_id,
                        TopicProgress.topic_id == session.topic_id,
                    )
                ).first()

                if progress is not None:
                    lessons = db.scalars(
                        select(LearningLesson).where(
                            LearningLesson.session_id == session.session_id
                        )
                    ).all()

                    completed = sum(
                        1 for item in lessons
                        if item.status == "completed"
                    )

                    progress.lessons_completed = completed

                    if completed == len(lessons) and lessons:
                        progress.status = "completed"
                    else:
                        progress.status = "in_progress"

                db.commit()
                return True

            except Exception:
                db.rollback()
                raise

    def update_session_status(
        self,
        session_id: str,
        status: str,
    ):
        with SessionLocal() as db:
            try:
                learning_session = db.get(
                    LearningSession,
                    session_id,
                )

                if learning_session is None:
                    return False

                learning_session.status = status

                if status == "completed":
                    learning_session.completed_at = datetime.now(
                        timezone.utc
                    )

                db.commit()
                return True

            except Exception:
                db.rollback()
                raise

    def get_topic_progress(
        self,
        roadmap_id: str,
        week_id: str,
        topic_id: str,
    ):
        with SessionLocal() as db:
            statement = select(TopicProgress).where(
                TopicProgress.roadmap_id == roadmap_id,
                TopicProgress.week_id == week_id,
                TopicProgress.topic_id == topic_id,
            )

            return db.scalars(statement).first()
