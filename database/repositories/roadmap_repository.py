
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.connection import SessionLocal
from database.models import Roadmap, RoadmapWeek


class RoadmapRepository:
    """Handles persistent database operations for preparation roadmaps."""

    def create_roadmap(
        self,
        roadmap_id: str,
        domain: str,
        target_role: str,
        experience: str,
        duration_weeks: int,
        weekly_hours: int,
        weeks: list[dict],
    ):
        with SessionLocal() as db:
            try:
                existing_versions = db.scalars(
                    select(Roadmap.version)
                    .where(
                        Roadmap.domain == domain,
                        Roadmap.target_role == target_role,
                    )
                    .order_by(Roadmap.version.desc())
                ).first()

                version = (existing_versions or 0) + 1

                roadmap = Roadmap(
                    roadmap_id=roadmap_id,
                    domain=domain,
                    target_role=target_role,
                    experience=experience,
                    duration_weeks=duration_weeks,
                    weekly_hours=weekly_hours,
                    version=version,
                    status="active",
                )

                for week_data in weeks:
                    roadmap.weeks.append(
                        RoadmapWeek(
                            week_id=week_data["week_id"],
                            week_number=week_data["week_number"],
                            title=week_data["title"],
                            goal=week_data["goal"],
                            topics=week_data["topics"],
                            learning_activities=week_data["learning_activities"],
                            practice_tasks=week_data["practice_tasks"],
                            checkpoint=week_data["checkpoint"],
                            status="not_started",
                        )
                    )

                db.add(roadmap)
                db.commit()
                db.refresh(roadmap)

                return roadmap.roadmap_id

            except Exception:
                db.rollback()
                raise

    def get_roadmap(self, roadmap_id: str):
        with SessionLocal() as db:
            statement = (
                select(Roadmap)
                .options(selectinload(Roadmap.weeks))
                .where(Roadmap.roadmap_id == roadmap_id)
            )

            return db.scalars(statement).first()

    def get_all_roadmaps(self):
        with SessionLocal() as db:
            statement = (
                select(Roadmap)
                .order_by(Roadmap.created_at.desc())
            )

            roadmaps = db.scalars(statement).all()

            return [
                {
                    "roadmap_id": roadmap.roadmap_id,
                    "domain": roadmap.domain,
                    "target_role": roadmap.target_role,
                    "experience": roadmap.experience,
                    "duration_weeks": roadmap.duration_weeks,
                    "weekly_hours": roadmap.weekly_hours,
                    "version": roadmap.version,
                    "status": roadmap.status,
                    "created_at": roadmap.created_at.isoformat(),
                }
                for roadmap in roadmaps
            ]

    def get_roadmap_versions(
        self,
        domain: str,
        target_role: str,
    ):
        with SessionLocal() as db:
            statement = (
                select(Roadmap)
                .where(
                    Roadmap.domain == domain,
                    Roadmap.target_role == target_role,
                )
                .order_by(Roadmap.version.desc())
            )

            roadmaps = db.scalars(statement).all()

            return [
                {
                    "roadmap_id": roadmap.roadmap_id,
                    "version": roadmap.version,
                    "created_at": roadmap.created_at.isoformat(),
                    "status": roadmap.status,
                }
                for roadmap in roadmaps
            ]

    def update_week_status(
        self,
        roadmap_id: str,
        week_number: int,
        status: str,
    ):
        with SessionLocal() as db:
            statement = select(RoadmapWeek).where(
                RoadmapWeek.roadmap_id == roadmap_id,
                RoadmapWeek.week_number == week_number,
            )

            week = db.scalars(statement).first()

            if week is None:
                return False

            week.status = status
            db.commit()

            return True
