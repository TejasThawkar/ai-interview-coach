
from uuid import uuid4

from fastapi import HTTPException

from src.orchestrator import InterviewOrchestrator
from database.repositories.roadmap_repository import RoadmapRepository


class RoadmapService:
    """Manages preparation roadmap generation and persistence."""

    ALLOWED_WEEK_STATUSES = {
        "not_started",
        "in_progress",
        "completed",
    }

    def __init__(
        self,
        orchestrator=None,
        repository=None,
    ):
        self.orchestrator = orchestrator or InterviewOrchestrator()
        self.repository = repository or RoadmapRepository()

    async def generate_roadmap(
        self,
        domain: str,
        target_role: str,
        experience: str,
        duration_weeks: int,
        weekly_hours: int,
    ):
        # Generate a structured roadmap using the Planner Agent.
        generated = await self.orchestrator.generate_preparation_roadmap(
            domain=domain,
            target_role=target_role,
            experience=experience,
            duration_weeks=duration_weeks,
            weekly_hours=weekly_hours,
        )

        roadmap_id = str(uuid4())

        # Prepare weekly plans for database persistence.
        weeks = [
            {
                "week_id": str(uuid4()),
                "week_number": week.week_number,
                "title": week.title,
                "goal": week.goal,
                "topics": week.topics,
                "learning_activities": week.learning_activities,
                "practice_tasks": week.practice_tasks,
                "checkpoint": week.checkpoint,
            }
            for week in generated.weeks
        ]

        # Persist the generated roadmap.
        self.repository.create_roadmap(
            roadmap_id=roadmap_id,
            domain=domain,
            target_role=target_role,
            experience=experience,
            duration_weeks=duration_weeks,
            weekly_hours=weekly_hours,
            weeks=weeks,
        )

        return self.get_roadmap(roadmap_id)

    def get_roadmap(self, roadmap_id: str):
        roadmap = self.repository.get_roadmap(roadmap_id)

        if roadmap is None:
            raise HTTPException(
                status_code=404,
                detail="Preparation roadmap not found.",
            )

        return {
            "roadmap_id": roadmap.roadmap_id,
            "domain": roadmap.domain,
            "target_role": roadmap.target_role,
            "experience": roadmap.experience,
            "duration_weeks": roadmap.duration_weeks,
            "weekly_hours": roadmap.weekly_hours,
            "version": roadmap.version,
            "status": roadmap.status,
            "created_at": roadmap.created_at.isoformat(),
            "weeks": [
                {
                    "week_id": week.week_id,
                    "week_number": week.week_number,
                    "title": week.title,
                    "goal": week.goal,
                    "topics": week.topics,
                    "learning_activities": week.learning_activities,
                    "practice_tasks": week.practice_tasks,
                    "checkpoint": week.checkpoint,
                    "status": week.status,
                }
                for week in roadmap.weeks
            ],
        }

    def get_all_roadmaps(self):
        return self.repository.get_all_roadmaps()

    def get_roadmap_versions(
        self,
        domain: str,
        target_role: str,
    ):
        return self.repository.get_roadmap_versions(
            domain=domain,
            target_role=target_role,
        )

    def update_week_status(
        self,
        roadmap_id: str,
        week_number: int,
        status: str,
    ):
        if status not in self.ALLOWED_WEEK_STATUSES:
            raise HTTPException(
                status_code=422,
                detail=(
                    "Invalid week status. Allowed values: "
                    "not_started, in_progress, completed."
                ),
            )

        updated = self.repository.update_week_status(
            roadmap_id=roadmap_id,
            week_number=week_number,
            status=status,
        )

        if not updated:
            raise HTTPException(
                status_code=404,
                detail="Roadmap or week not found.",
            )

        return {
            "roadmap_id": roadmap_id,
            "week_number": week_number,
            "status": status,
            "message": "Weekly progress updated successfully.",
        }

    async def close(self):
        await self.orchestrator.close()
