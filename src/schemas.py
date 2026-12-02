
from pydantic import BaseModel, Field, model_validator


class InterviewEvaluation(BaseModel):
    score: int = Field(ge=0, le=10)
    technical_accuracy: int = Field(ge=0, le=10)
    explanation_quality: int = Field(ge=0, le=10)

    strengths: list[str]
    weaknesses: list[str]
    improvement_suggestions: list[str]

    overall_feedback: str


class ProviderResult(BaseModel):
    provider: str
    model: str
    fallback_used: bool
    latency_seconds: float
    evaluation: InterviewEvaluation


class TextProviderResult(BaseModel):
    provider: str
    model: str
    fallback_used: bool
    latency_seconds: float
    text: str



from pydantic import BaseModel, Field


class InterviewCoachFeedback(BaseModel):
    performance_summary: str

    topics_to_revise: list[str]

    recommended_actions: list[str]

    practice_questions: list[str]

    preparation_priority: str = Field(
        description="High, Medium, or Low"
    )

    motivational_feedback: str


class RoadmapWeekPlan(BaseModel):
    week_number: int = Field(ge=1)
    title: str
    goal: str
    topics: list[str] = Field(min_length=1)
    learning_activities: list[str] = Field(min_length=1)
    practice_tasks: list[str] = Field(min_length=1)
    checkpoint: str


class PreparationRoadmap(BaseModel):
    domain: str
    target_role: str
    experience: str
    duration_weeks: int = Field(ge=1, le=52)
    weekly_hours: int = Field(ge=1, le=80)
    summary: str
    learning_outcomes: list[str]
    weeks: list[RoadmapWeekPlan]

    @model_validator(mode="after")
    def validate_weekly_plan(self):
        if len(self.weeks) != self.duration_weeks:
            raise ValueError(
                "Number of weekly plans must match duration_weeks."
            )

        expected_numbers = list(
            range(1, self.duration_weeks + 1)
        )
        actual_numbers = [
            week.week_number for week in self.weeks
        ]

        if actual_numbers != expected_numbers:
            raise ValueError(
                "Week numbers must be sequential, starting from 1."
            )

        return self


class LearningPracticeQuestion(BaseModel):
    question: str
    expected_answer: str
    hint: str


class LearningLessonContent(BaseModel):
    title: str
    objective: str
    explanation: str
    key_concepts: list[str] = Field(min_length=1)
    examples: list[str] = Field(min_length=1)
    key_takeaways: list[str] = Field(min_length=1)
    practice_questions: list[LearningPracticeQuestion] = Field(
        min_length=1
    )


class LearningAssessment(BaseModel):
    score: int = Field(ge=0, le=10)
    feedback: str
    strengths: list[str]
    improvement_areas: list[str]


class LearningLessonPlan(BaseModel):
    topic_name: str
    lessons: list[LearningLessonContent] = Field(min_length=1)
