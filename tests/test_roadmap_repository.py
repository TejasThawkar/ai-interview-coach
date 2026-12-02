
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database.models import Roadmap, RoadmapWeek
from database.repositories.roadmap_repository import RoadmapRepository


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
        "database.repositories.roadmap_repository.SessionLocal",
        TestSessionLocal,
    )

    yield RoadmapRepository()

    engine.dispose()


def sample_week(week_number=1):
    return {
        "week_id": f"week-{week_number}",
        "week_number": week_number,
        "title": f"Week {week_number}: Core Java",
        "goal": "Understand Java fundamentals.",
        "topics": ["OOP", "Collections"],
        "learning_activities": ["Study concepts", "Review examples"],
        "practice_tasks": ["Solve coding problems"],
        "checkpoint": "Explain OOP concepts.",
    }



def create_sample_roadmap(repository, roadmap_id="roadmap-1"):
    return repository.create_roadmap(
        roadmap_id=roadmap_id,
        domain="Java Backend Developer",
        target_role="Java Developer",
        experience="2 years",
        duration_weeks=4,
        weekly_hours=10,
        weeks=[
            sample_week(1) | {"week_id": f"{roadmap_id}-week-1"},
            sample_week(2) | {"week_id": f"{roadmap_id}-week-2"},
        ],
    )



def test_create_and_retrieve_roadmap(repository):
    roadmap_id = create_sample_roadmap(repository)

    roadmap = repository.get_roadmap(roadmap_id)

    assert roadmap is not None
    assert roadmap.domain == "Java Backend Developer"
    assert roadmap.target_role == "Java Developer"
    assert roadmap.duration_weeks == 4
    assert len(roadmap.weeks) == 2
    assert roadmap.weeks[0].week_number == 1
    assert roadmap.weeks[0].status == "not_started"


def test_roadmap_versioning(repository):
    first_id = create_sample_roadmap(
        repository,
        roadmap_id="roadmap-1",
    )

    second_id = create_sample_roadmap(
        repository,
        roadmap_id="roadmap-2",
    )

    first = repository.get_roadmap(first_id)
    second = repository.get_roadmap(second_id)

    assert first.version == 1
    assert second.version == 2


def test_get_roadmap_versions(repository):
    create_sample_roadmap(repository, "roadmap-1")
    create_sample_roadmap(repository, "roadmap-2")

    versions = repository.get_roadmap_versions(
        "Java Backend Developer",
        "Java Developer",
    )

    assert len(versions) == 2
    assert versions[0]["version"] == 2
    assert versions[1]["version"] == 1


def test_update_week_status(repository):
    roadmap_id = create_sample_roadmap(repository)

    result = repository.update_week_status(
        roadmap_id,
        week_number=1,
        status="completed",
    )

    roadmap = repository.get_roadmap(roadmap_id)

    assert result is True
    assert roadmap.weeks[0].status == "completed"


def test_update_nonexistent_week(repository):
    roadmap_id = create_sample_roadmap(repository)

    result = repository.update_week_status(
        roadmap_id,
        week_number=10,
        status="completed",
    )

    assert result is False
