
from fastapi import APIRouter, Request

from api.schemas import (
    StartLearningSessionRequest,
    LearningSessionResponse,
    LearningSessionDetailResponse,
    SubmitLearningAnswerRequest,
    UpdateLessonStatusRequest,
)

router = APIRouter(
    prefix="/api/learning",
    tags=["Guided Learning"],
)


@router.post(
    "/sessions",
    response_model=LearningSessionResponse,
)
async def start_learning_session(
    payload: StartLearningSessionRequest,
    request: Request,
):
    service = request.app.state.learning_service

    return service.start_learning_session(
        roadmap_id=payload.roadmap_id,
        week_id=payload.week_id,
        topic_id=payload.topic_id,
        topic_name=payload.topic_name,
    )


@router.post("/sessions/{session_id}/generate")
async def generate_lessons(
    session_id: str,
    request: Request,
):
    service = request.app.state.learning_service

    return await service.generate_lessons(session_id)


@router.get(
    "/sessions/{session_id}",
    response_model=LearningSessionDetailResponse,
)
async def get_learning_session(
    session_id: str,
    request: Request,
):
    service = request.app.state.learning_service

    return service.get_learning_session(session_id)


@router.post(
    "/sessions/{session_id}/lessons/{lesson_id}/answers",
)
async def submit_practice_answer(
    session_id: str,
    lesson_id: str,
    payload: SubmitLearningAnswerRequest,
    request: Request,
):
    service = request.app.state.learning_service

    return await service.submit_practice_answer(
        session_id=session_id,
        lesson_id=lesson_id,
        question_index=payload.question_index,
        learner_answer=payload.learner_answer,
    )


@router.patch("/lessons/{lesson_id}/status")
async def update_lesson_status(
    lesson_id: str,
    payload: UpdateLessonStatusRequest,
    request: Request,
):
    service = request.app.state.learning_service

    return service.update_lesson_status(
        lesson_id=lesson_id,
        status=payload.status,
    )


@router.post("/sessions/{session_id}/complete")
async def complete_learning_session(
    session_id: str,
    request: Request,
):
    service = request.app.state.learning_service

    return service.complete_learning_session(session_id)



@router.get("/progress")
async def get_topic_progress(
    request: Request,
    roadmap_id: str,
    week_id: str,
    topic_id: str,
):
    service = request.app.state.learning_service

    return service.get_topic_progress(
        roadmap_id=roadmap_id,
        week_id=week_id,
        topic_id=topic_id,
    )
