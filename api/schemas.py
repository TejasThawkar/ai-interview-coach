
from pydantic import BaseModel, Field


class StartInterviewRequest(BaseModel):
    experience: str = Field(
        min_length=1,
        description="Candidate's professional experience"
    )
    domain: str = Field(
        min_length=1,
        description="Interview domain or job role"
    )


class SubmitAnswerRequest(BaseModel):
    candidate_answer: str = Field(min_length=1)


class InterviewResponse(BaseModel):
    interview_id: str
    question: str
    status: str


class AnswerResponse(BaseModel):
    interview_id: str
    question: str
    candidate_answer: str
    next_question: str
    status: str


# -------------------------------
# Preparation Roadmap Schemas
# -------------------------------

class GenerateRoadmapRequest(BaseModel):
    domain: str = Field(min_length=1)
    target_role: str = Field(min_length=1)
    experience: str = Field(min_length=1)
    duration_weeks: int = Field(ge=1, le=52)
    weekly_hours: int = Field(ge=1, le=80)


class RoadmapWeekResponse(BaseModel):
    week_id: str
    week_number: int
    title: str
    goal: str
    topics: list[str]
    learning_activities: list[str]
    practice_tasks: list[str]
    checkpoint: str
    status: str


class RoadmapResponse(BaseModel):
    roadmap_id: str
    domain: str
    target_role: str
    experience: str
    duration_weeks: int
    weekly_hours: int
    version: int
    status: str
    created_at: str
    weeks: list[RoadmapWeekResponse]


class RoadmapVersionResponse(BaseModel):
    roadmap_id: str
    version: int
    created_at: str
    status: str

class RoadmapListItemResponse(BaseModel):
    roadmap_id: str
    domain: str
    target_role: str
    experience: str
    duration_weeks: int
    weekly_hours: int
    version: int
    status: str
    created_at: str

class UpdateWeekStatusRequest(BaseModel):
    status: str = Field(
        pattern="^(not_started|in_progress|completed)$"
    )


class UpdateWeekStatusResponse(BaseModel):
    roadmap_id: str
    week_number: int
    status: str
    message: str


# -------------------------------
# Guided Learning Schemas
# -------------------------------

class StartLearningSessionRequest(BaseModel):
    roadmap_id: str = Field(min_length=1)
    week_id: str = Field(min_length=1)
    topic_id: str = Field(min_length=1)
    topic_name: str = Field(min_length=1)


class LearningSessionResponse(BaseModel):
    session_id: str
    roadmap_id: str
    week_id: str
    topic_id: str
    topic_name: str
    status: str
    created_at: str



class LearningPracticeQuestionResponse(BaseModel):
    question: str
    hint: str


class LearningAttemptResponse(BaseModel):
    attempt_id: str
    lesson_id: str
    question: str
    learner_answer: str
    score: int
    feedback: str
    strengths: list[str]
    improvement_areas: list[str]
    created_at: str


class LearningLessonResponse(BaseModel):
    lesson_id: str
    lesson_number: int
    title: str
    objective: str
    explanation: str
    key_concepts: list[str]
    examples: list[str]
    key_takeaways: list[str]
    practice_questions: list[LearningPracticeQuestionResponse]
    status: str
    attempts: list[LearningAttemptResponse] = Field(default_factory=list)


class LearningSessionDetailResponse(BaseModel):
    session_id: str
    roadmap_id: str
    week_id: str
    topic_id: str
    topic_name: str
    status: str
    created_at: str
    completed_at: str | None = None
    lessons: list[LearningLessonResponse]


class SubmitLearningAnswerRequest(BaseModel):
    question_index: int = Field(ge=0)
    learner_answer: str = Field(min_length=1)


class UpdateLessonStatusRequest(BaseModel):
    status: str = Field(
        pattern="^(not_started|in_progress|completed)$"
    )


# -------------------------------
# Personal Knowledge Base (RAG) Schemas
# -------------------------------

class KnowledgeBaseUploadResponse(BaseModel):
    source: str
    pages: int
    chunks: int
    status: str


class KnowledgeBaseDocumentResponse(BaseModel):
    source: str
    chunks: int


class KnowledgeBaseDocumentListResponse(BaseModel):
    documents: list[KnowledgeBaseDocumentResponse]
    total_documents: int


class AskKnowledgeBaseRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=3, ge=1, le=10)


class KnowledgeBaseSourceResponse(BaseModel):
    citation_id: str
    source: str
    page_number: int | None = None
    chunk_id: str


class AskKnowledgeBaseResponse(BaseModel):
    answer: str
    sources: list[KnowledgeBaseSourceResponse]
    provider: str | None = None
    model: str | None = None
    fallback_used: bool
    latency_seconds: float


class KnowledgeBaseDeleteResponse(BaseModel):
    source: str
    deleted_chunks: int
    message: str
