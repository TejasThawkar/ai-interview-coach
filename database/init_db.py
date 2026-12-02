
from database.connection import Base, engine, init_db

# Import models so SQLAlchemy registers their tables
from database.models import (
    Interview,
    Answer,
    Evaluation,
    Coaching,
)


def initialize_database():
    print("Initializing AI Interview Coach database...")

    init_db()

    print("Database initialized successfully.")
    print(f"Database location: {engine.url.database}")

    print("\nRegistered tables:")

    for table_name in Base.metadata.tables:
        print(f"- {table_name}")


if __name__ == "__main__":
    initialize_database()
