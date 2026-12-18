
from contextlib import asynccontextmanager

from fastapi import FastAPI
import os
import requests

from database.connection import init_db
from api.services.interview_service import InterviewService
from api.services.roadmap_service import RoadmapService
from api.services.learning_service import LearningService

from api.services.knowledge_base_service import KnowledgeBaseService
from api.routes.knowledge_base_routes import router as knowledge_base_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting AI Interview Coach...")

    init_db()
    print("Database initialized.")

    app.state.interview_service = InterviewService()
    print("Interview service initialized.")

    app.state.roadmap_service = RoadmapService()
    print("Roadmap service initialized.")

    app.state.learning_service = LearningService()
    print("Learning service initialized.")

    app.state.knowledge_base_service = KnowledgeBaseService()
    print("Knowledge Base service initialized.")

    yield

    print("Shutting down AI Interview Coach...")

    await app.state.roadmap_service.close()
    print("Roadmap service closed.")

    await app.state.interview_service.close()
    print("Interview service closed.")

    app.state.knowledge_base_service.close()
    print("Knowledge Base service closed.")


app = FastAPI(
    title="AI Interview Coach API",
    description="AI-powered interview preparation and mock interview platform.",
    version="1.0.0",
    lifespan=lifespan,
)


from api.routes.interview_routes import router as interview_router
from api.routes.topic_routes import router as topic_router
from api.routes.roadmap_routes import router as roadmap_router
from api.routes.learning_routes import router as learning_router

app.include_router(interview_router)
app.include_router(topic_router)
app.include_router(roadmap_router)
app.include_router(learning_router)
app.include_router(knowledge_base_router)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "AI Interview Coach",
    }

@app.get("/api/settings")
async def get_application_settings():
    """Return safe, read-only application configuration."""

    ollama_url = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    ).rstrip("/")

    ollama_connected = False

    try:
        response = requests.get(
            f"{ollama_url}/api/tags",
            timeout=3
        )
        ollama_connected = response.status_code == 200
    except requests.RequestException:
        ollama_connected = False

    return {
        "application": {
            "name": "AI Interview Coach",
            "version": app.version,
        },
        "ai": {
            "provider": os.getenv("AI_PROVIDER", "auto").lower(),
            "gemini_model": os.getenv(
                "GEMINI_MODEL",
                "gemini-3.5-flash"
            ),
            "gemini_configured": bool(os.getenv("GEMINI_API_KEY")),
            "ollama_model": os.getenv(
                "OLLAMA_MODEL",
                "qwen3:8b"
            ),
            "ollama_base_url": ollama_url,
            "ollama_connected": ollama_connected,
        },
    }