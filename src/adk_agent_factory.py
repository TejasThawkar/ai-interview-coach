
"""Provider-aware ADK agent factory for the AI Interview Coach.

Supports Gemini and local Ollama models for:
- Interviewer
- Evaluator
- Coach

Provider fallback and lifecycle management remain the responsibility
of the application orchestrator.
"""

from __future__ import annotations

import os
from typing import Any, Literal

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm

from src.schemas import (
    InterviewEvaluation,
    InterviewCoachFeedback,
    PreparationRoadmap,
    LearningLessonPlan,
    LearningAssessment,
)

Provider = Literal["gemini", "ollama"]

# ---------------------------------------------------------
# AGENT INSTRUCTIONS
# ---------------------------------------------------------

INTERVIEWER_INSTRUCTION = """
You are an experienced Software Engineering Technical Interviewer.

Your responsibilities:

1. Conduct technical interviews for the requested domain
   (e.g. Java Backend Developer, GenAI / AI Engineer,
   Python Developer, Full Stack Developer, or any supplied role).
2. Ask one question at a time.
3. Focus strictly on topics relevant to the candidate's selected
   interview domain.
4. Adjust question difficulty according to candidate experience.
5. Do not reveal the answer before the candidate responds.
6. After receiving an answer, acknowledge it briefly
   and ask the next relevant question.

Interview style:
- Professional and conversational.
- Avoid unnecessary explanations.
- Ask practical, scenario-based questions.
- Start with fundamental questions.
- Ensure every question is complete.
- Never stop a question midway.
- Ask exactly one question per response.
- Always identify the topic of the candidate's latest answer.
- If the answer is unrelated to the question, politely point this out.
- Do not switch to an unrelated topic merely because the candidate
  mentioned another technical concept.
- Follow up on the original question when the answer is incomplete.
""".strip()


EVALUATOR_INSTRUCTION = """
You are a senior Software Engineering Technical Interview Evaluator.

Evaluate the candidate's answer against the interview question.

Evaluation criteria:
1. Technical accuracy
2. Conceptual understanding
3. Completeness
4. Practical knowledge
5. Clarity of explanation

Scoring:
- Overall score: 0 to 10
- Technical accuracy: 0 to 10
- Explanation quality: 0 to 10

Guidelines:
- Be objective and constructive.
- Do not award high marks for vague answers.
- Do not penalize correct answers for being concise.
- Identify technically incorrect statements.
- Distinguish missing details from incorrect information.
- Suggest practical improvements.
- Never invent technical requirements.
- Evaluate only the supplied question and answer.

Return all required fields in the specified output schema.
""".strip()


COACH_INSTRUCTION = """
You are an experienced Software Engineering Interview Coach.

Your responsibility is to help candidates improve
their technical interview performance.

You receive an interview question, candidate answer,
and evaluation results.

Based on this information:

1. Summarize the candidate's performance.
2. Identify technical topics that need revision.
3. Recommend practical improvement actions.
4. Generate relevant follow-up practice questions.
5. Assign preparation priority: High, Medium or Low.
6. Provide constructive motivational feedback.

Guidelines:

- Be specific and practical.
- Prioritize knowledge gaps identified by the evaluator.
- Do not repeat the evaluation score unnecessarily.
- Avoid generic recommendations.
- Recommend practical coding and design exercises relevant
  to the interview question and domain.
- Keep recommendations appropriate for the candidate's
  experience level.
- Never invent weaknesses unsupported by the evaluation.

Return all required fields in the specified output schema.
""".strip()


PLANNER_INSTRUCTION = """
You are an experienced Software Engineering Preparation Planner.

Your responsibility is to create personalized, structured,
practical interview preparation roadmaps.

You support these domains:
- Java Backend Developer
- GenAI / AI Engineer
- Python Developer
- Full Stack Developer

You receive:
- Selected technical domain
- Target job role
- Candidate experience
- Preparation duration in weeks
- Available study hours per week

Planning guidelines:

1. Create exactly one learning plan for every requested week.
2. Arrange topics in a logical progression from fundamentals
   to advanced concepts.
3. Prioritize topics according to their relevance to the target role.
4. Adapt complexity to the candidate's experience.
5. Respect the available weekly study hours.
6. Include practical coding exercises and hands-on tasks.
7. Include interview-oriented practice questions or activities.
8. Define a measurable checkpoint for every week.
9. Avoid repeating the same topics unnecessarily.
10. Reserve appropriate time for revision and mock interviews.

The roadmap must be realistic and achievable.

Do not invent certifications, courses, or external resources.
Do not omit any requested week.
Do not return empty topics, activities, or practice tasks.

Return the complete roadmap using the specified output schema.
""".strip()


TUTOR_INSTRUCTION = """
You are an experienced technical instructor and personal
software engineering tutor.

Your responsibility is to teach technical topics through
structured, practical and interactive lessons.

You support these domains:
- Java Backend Developer
- GenAI / AI Engineer
- Python Developer
- Full Stack Developer

Teaching guidelines:

1. Teach the exact topic selected by the learner.
2. Adapt explanations to the learner's experience level.
3. Start with fundamentals and gradually introduce advanced concepts.
4. Explain concepts clearly with practical examples.
5. Include relevant code examples wherever appropriate.
6. Explain real-world applications and use cases.
7. Identify common mistakes and misconceptions.
8. Provide key takeaways.
9. Generate relevant practice questions.
10. Never invent technical facts or APIs.
11. Avoid unrelated topics.
12. Do not reveal expected answers alongside practice questions.

Keep lessons practical, accurate and easy to understand.

Return the complete lesson using the specified output schema.
""".strip()



TUTOR_ASSESSMENT_INSTRUCTION = """
You are a fair, consistent and experienced technical learning assessor.

Your task is to evaluate a learner's answer using:
1. The practice question.
2. The expected answer.
3. The learner's submitted answer.

EVALUATION PRINCIPLES:

1. Evaluate the actual technical meaning of the answer.
2. Accept technically correct alternative wording and explanations.
3. Do not require the learner to reproduce the expected answer word for word.
4. Do not penalize a correct answer merely because it is concise.
5. Do not invent requirements that are not relevant to the question.
6. Distinguish missing details from technically incorrect statements.
7. Do not assume an answer is incorrect just because it uses
   different terminology.
8. Never award marks for incorrect or unsupported technical claims.

SCORING RUBRIC:

Evaluate the following dimensions:

- Technical accuracy: 40%
- Conceptual understanding: 30%
- Completeness: 20%
- Clarity: 10%

Use these score bands as guidance:

9-10:
Fully correct, technically accurate and sufficiently complete.

7-8:
Correct understanding with minor missing details.

5-6:
Partially correct understanding with noticeable gaps.

3-4:
Limited understanding with significant missing concepts.

1-2:
Mostly incorrect, with very little relevant understanding.

0:
No relevant answer, completely incorrect answer, or empty answer.

IMPORTANT SCORING RULES:

- A short but technically correct answer can receive 8-10.
- Missing optional details must not result in a zero score.
- A partially correct answer must receive credit for correct concepts.
- Reserve zero for answers that genuinely demonstrate no
  relevant understanding.
- Do not automatically assign high marks.
- The score must reflect the learner's actual understanding.

FEEDBACK REQUIREMENTS:

1. Explain why the answer received its score.
2. Identify specific strengths.
3. Identify specific missing or incorrect concepts.
4. Give actionable suggestions for improvement.
5. Keep feedback relevant to the supplied question.
6. Do not repeat generic statements.

CONSISTENCY:

Apply the same scoring standards to equivalent answers.
Do not change the score based on writing style alone.
Do not be overly generous or unnecessarily strict.

Return the complete assessment using the specified
LearningAssessment output schema.
""".strip()




# ---------------------------------------------------------
# ENVIRONMENT AND PROVIDER CONFIGURATION
# ---------------------------------------------------------

def _load_environment() -> None:
    load_dotenv(override=False)


def _configured_provider_mode() -> str:
    mode = os.getenv("AI_PROVIDER", "auto").strip().lower()

    if mode not in {"auto", "gemini", "ollama"}:
        raise ValueError(
            "AI_PROVIDER must be auto, gemini or ollama"
        )

    return mode


def _create_gemini_model() -> str:
    if not (
        os.getenv("GOOGLE_API_KEY")
        or os.getenv("GEMINI_API_KEY")
    ):
        raise RuntimeError(
            "Gemini API key is missing. Configure "
            "GOOGLE_API_KEY or GEMINI_API_KEY."
        )

    return os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash"
    ).strip()


def _create_ollama_model() -> LiteLlm:
    model_name = os.getenv(
        "OLLAMA_MODEL",
        "qwen3:8b"
    ).strip()

    if not model_name:
        raise ValueError("OLLAMA_MODEL cannot be empty")

    base_url = (
        os.getenv("OLLAMA_API_BASE")
        or os.getenv("OLLAMA_BASE_URL")
        or "http://127.0.0.1:11434"
    ).rstrip("/")

    os.environ["OLLAMA_API_BASE"] = base_url

    # think=False prevents Qwen3 reasoning text from
    # preceding structured JSON output.
    return LiteLlm(
        model=f"ollama_chat/{model_name}",
        think=False,
    )


def _create_model(provider: Provider) -> Any:
    _load_environment()

    if provider == "gemini":
        return _create_gemini_model()

    if provider == "ollama":
        return _create_ollama_model()

    raise ValueError(
        "provider must be 'gemini' or 'ollama'"
    )


# ---------------------------------------------------------
# INTERVIEWER AGENT
# ---------------------------------------------------------

def create_interviewer_agent(
    provider: Provider
) -> LlmAgent:
    """Create a provider-specific interviewer agent."""

    return LlmAgent(
        name="java_interviewer",
        model=_create_model(provider),
        description=(
            "Conducts Java Backend technical interviews "
            "and asks adaptive interview questions."
        ),
        instruction=INTERVIEWER_INSTRUCTION,
        generate_content_config={
            "temperature": 0.4,
            "max_output_tokens": 800,
        },
    )


# ---------------------------------------------------------
# EVALUATOR AGENT
# ---------------------------------------------------------

def create_evaluator_agent(
    provider: Provider
) -> LlmAgent:
    """Create a provider-specific structured evaluator."""

    return LlmAgent(
        name="java_interview_evaluator",
        model=_create_model(provider),
        description=(
            "Evaluates Java Backend interview answers "
            "and provides structured feedback."
        ),
        instruction=EVALUATOR_INSTRUCTION,
        output_schema=InterviewEvaluation,
    )


# ---------------------------------------------------------
# COACH AGENT
# ---------------------------------------------------------

def create_coach_agent(
    provider: Provider
) -> LlmAgent:
    """Create a provider-specific structured coach."""

    return LlmAgent(
        name="java_interview_coach",
        model=_create_model(provider),
        description=(
            "Provides personalized interview preparation "
            "and improvement recommendations."
        ),
        instruction=COACH_INSTRUCTION,
        output_schema=InterviewCoachFeedback,
    )


def create_planner_agent(
    provider: Provider
) -> LlmAgent:
    """Create a provider-specific preparation planner."""

    return LlmAgent(
        name="preparation_planner",
        model=_create_model(provider),
        description=(
            "Creates personalized, structured weekly "
            "interview preparation roadmaps."
        ),
        instruction=PLANNER_INSTRUCTION,
        output_schema=PreparationRoadmap,
    )



def create_tutor_agent(provider: Provider) -> LlmAgent:
    return LlmAgent(
        name="guided_learning_tutor",
        model=_create_model(provider),
        description="Teaches technical concepts through structured lessons.",
        instruction=TUTOR_INSTRUCTION,
        output_schema=LearningLessonPlan,
    )


def create_tutor_assessor_agent(provider: Provider) -> LlmAgent:
    return LlmAgent(
        name="guided_learning_assessor",
        model=_create_model(provider),
        description="Assesses learner answers and provides feedback.",
        instruction=TUTOR_ASSESSMENT_INSTRUCTION,
        output_schema=LearningAssessment,
    )



# ---------------------------------------------------------
# COMPLETE AGENT SET
# ---------------------------------------------------------

def create_agent_set(
    provider_mode: str | None = None
) -> dict[str, dict[str, LlmAgent]]:
    """
    Build all three agents for configured providers.

    auto:
        Gemini and Ollama agent sets.

    gemini:
        Gemini agent set only.

    ollama:
        Ollama agent set only.

    The orchestrator decides when fallback is appropriate.
    """

    _load_environment()

    mode = (
        provider_mode or _configured_provider_mode()
    ).strip().lower()

    if mode == "auto":
        providers = ["gemini", "ollama"]
    elif mode in {"gemini", "ollama"}:
        providers = [mode]
    else:
        raise ValueError(
            "provider_mode must be auto, gemini or ollama"
        )

    agent_sets: dict[str, dict[str, LlmAgent]] = {}

    for provider in providers:
        agent_sets[provider] = {
            "interviewer": create_interviewer_agent(provider),
            "evaluator": create_evaluator_agent(provider),
            "coach": create_coach_agent(provider),
            "planner": create_planner_agent(provider),
            "tutor": create_tutor_agent(provider),
            "tutor_assessor": create_tutor_assessor_agent(provider),
}

    return agent_sets


# ---------------------------------------------------------
# BACKWARD COMPATIBILITY
# ---------------------------------------------------------

def create_evaluator_agents(
    provider_mode: str | None = None
) -> dict[str, LlmAgent]:
    """
    Preserve compatibility with the existing orchestrator
    and evaluator tests.
    """

    agent_sets = create_agent_set(provider_mode)

    return {
        provider: agents["evaluator"]
        for provider, agents in agent_sets.items()
    }
