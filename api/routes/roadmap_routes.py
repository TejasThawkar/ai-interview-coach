
from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, Request

from api.schemas import (
    GenerateRoadmapRequest,
    RoadmapResponse,
    RoadmapVersionResponse,
    UpdateWeekStatusRequest,
    UpdateWeekStatusResponse,
    RoadmapListItemResponse,
)

router = APIRouter(
    prefix="/api/roadmaps",
    tags=["Preparation Roadmaps"],
)


@router.post(
    "/generate",
    response_model=RoadmapResponse,
)
async def generate_roadmap(
    payload: GenerateRoadmapRequest,
    request: Request,
):
    service = request.app.state.roadmap_service

    return await service.generate_roadmap(
        domain=payload.domain,
        target_role=payload.target_role,
        experience=payload.experience,
        duration_weeks=payload.duration_weeks,
        weekly_hours=payload.weekly_hours,
    )

@router.get(
    "",
    response_model=list[RoadmapListItemResponse],
)
async def get_all_roadmaps(request: Request):
    service = request.app.state.roadmap_service
    return service.get_all_roadmaps()

@router.get(
    "/versions",
    response_model=list[RoadmapVersionResponse],
)
async def get_roadmap_versions(
    request: Request,
    domain: str = Query(min_length=1),
    target_role: str = Query(min_length=1),
):
    service = request.app.state.roadmap_service

    return service.get_roadmap_versions(
        domain=domain,
        target_role=target_role,
    )


@router.get(
    "/{roadmap_id}",
    response_model=RoadmapResponse,
)
async def get_roadmap(
    roadmap_id: str,
    request: Request,
):
    service = request.app.state.roadmap_service
    return service.get_roadmap(roadmap_id)


@router.patch(
    "/{roadmap_id}/weeks/{week_number}/status",
    response_model=UpdateWeekStatusResponse,
)
async def update_week_status(
    roadmap_id: str,
    week_number: int,
    payload: UpdateWeekStatusRequest,
    request: Request,
):
    if week_number < 1:
        raise HTTPException(
            status_code=422,
            detail="Week number must be at least 1.",
        )

    service = request.app.state.roadmap_service

    return service.update_week_status(
        roadmap_id=roadmap_id,
        week_number=week_number,
        status=payload.status,
    )
