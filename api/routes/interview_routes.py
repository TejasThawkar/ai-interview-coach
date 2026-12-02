
from fastapi import APIRouter, Request

from api.schemas import (
    StartInterviewRequest,
    SubmitAnswerRequest,
)

router = APIRouter(
    prefix="/api/interviews",
    tags=["Interviews"],
)

@router.get("/")
async def get_all_interviews(request: Request):
    """Retrieve all saved interviews."""
    service = request.app.state.interview_service
    return service.get_all_interviews()


@router.post("/{interview_id}/resume")
async def resume_interview(
    interview_id: str,
    request: Request,
):
    """Restore an in-progress interview session."""
    service = request.app.state.interview_service

    interview, orchestrator = service._get_active_session(
        interview_id
    )

    return {
        "interview_id": interview.interview_id,
        "domain": interview.domain,
        "experience": interview.experience,
        "current_question": interview.current_question,
        "status": interview.status,
        "message": "Interview session restored successfully.",
    }



@router.post("/start")
async def start_interview(
    payload: StartInterviewRequest,
    request: Request,
):
    service = request.app.state.interview_service

    return await service.start_interview(
        experience=payload.experience,
        domain=payload.domain,
    )


@router.post("/{interview_id}/answer")
async def submit_answer(
    interview_id: str,
    payload: SubmitAnswerRequest,
    request: Request,
):
    service = request.app.state.interview_service

    return await service.submit_answer(
        interview_id=interview_id,
        candidate_answer=payload.candidate_answer,
    )


@router.post("/{interview_id}/answers/{answer_id}/evaluate")
async def evaluate_answer(
    interview_id: str,
    answer_id: str,
    request: Request,
):
    service = request.app.state.interview_service

    result = await service.evaluate_answer(
        interview_id=interview_id,
        answer_id=answer_id,
    )

    return {
        "interview_id": interview_id,
        "answer_id": answer_id,
        "provider": result.provider,
        "model": result.model,
        "fallback_used": result.fallback_used,
        "latency_seconds": result.latency_seconds,
        "evaluation": result.evaluation.model_dump(),
    }


@router.post("/{interview_id}/answers/{answer_id}/coach")
async def generate_coaching(
    interview_id: str,
    answer_id: str,
    request: Request,
):
    service = request.app.state.interview_service

    result = await service.generate_coaching(
        interview_id=interview_id,
        answer_id=answer_id,
    )

    return {
        "interview_id": interview_id,
        "answer_id": answer_id,
        "coaching": result.model_dump(),
    }


@router.get("/{interview_id}/evaluation-summary")
async def get_interview_evaluation_summary(
    interview_id: str,
    request: Request,
):
    """Retrieve the overall evaluation summary."""
    service = request.app.state.interview_service

    return service.get_interview_evaluation_summary(interview_id)



@router.get("/{interview_id}/history")
async def get_interview_history(
    interview_id: str,
    request: Request,
):
    service = request.app.state.interview_service

    return service.get_interview_history(interview_id)



@router.post("/{interview_id}/complete")
async def complete_interview(
    interview_id: str,
    request: Request,
):
    service = request.app.state.interview_service

    return await service.complete_interview(interview_id)
