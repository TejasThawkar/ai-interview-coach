
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database directory
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# SQLite database file
DATABASE_PATH = DATA_DIR / "interview_coach.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"


# SQLAlchemy base class
class Base(DeclarativeBase):
    pass


# Database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)


# Database session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
