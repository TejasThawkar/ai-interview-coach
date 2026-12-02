
"""Application orchestration for the AI Interview Coach.

Coordinates interviewer, evaluator and coach agents.

Supports:
- Gemini-only mode
- Ollama-only mode
- Gemini-first automatic fallback to Ollama
- Multi-turn interview context preservation
- Structured evaluation and coaching responses
"""

from __future__ import annotations

import logging
import os
import re
import time
import uuid

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from src.adk_agent_factory import create_agent_set
from src.ai_provider import AIProviderError
from src.schemas import (
    InterviewEvaluation,
    InterviewCoachFeedback,
    ProviderResult,
    PreparationRoadmap,
    LearningLessonPlan,
    LearningAssessment,
)

logger = logging.getLogger(__name__)


class InterviewOrchestrator:
    """Coordinates interview agents and provider selection."""

    def __init__(self) -> None:
        load_dotenv(override=False)

        self.app_name = "ai_interview_coach"
        self.user_id = os.getenv("ADK_USER_ID", "test_candidate")
        self.provider_mode = os.getenv(
            "AI_PROVIDER", "auto"
        ).strip().lower()
        if self.provider_mode not in {"auto", "gemini", "ollama"}:
            raise ValueError(
                "AI_PROVIDER must be auto, gemini or ollama"
            )

        self.session_service = InMemorySessionService()

        # Create all configured provider-specific agent sets.
        agent_sets = create_agent_set(self.provider_mode)

        self.agent_runners: dict[str, dict[str, Runner]] = {}

        for provider, agents in agent_sets.items():
            self.agent_runners[provider] = {}

            for role, agent in agents.items():
                app_name = f"{self.app_name}_{role}_{provider}"

                self.agent_runners[provider][role] = Runner(
                    agent=agent,
                    app_name=app_name,
                    session_service=self.session_service,
                )

        # Backward-compatible runner references.
        default_provider = (
            "gemini" if "gemini" in self.agent_runners else "ollama"
        )

        self.interviewer_runner = self.agent_runners[
            default_provider
        ]["interviewer"]

        self.coach_runner = self.agent_runners[
            default_provider
        ]["coach"]

        self.evaluator_runners = {
            provider: runners["evaluator"]
            for provider, runners in self.agent_runners.items()
        }

        self.last_evaluation_result: ProviderResult | None = None

        # Application-level interview state.
        self.interview_session_id: str | None = None
        self.interview_history: list[dict[str, str]] = []

    # -----------------------------------------------------
    # SESSION MANAGEMENT
    # -----------------------------------------------------

    async def _ensure_session(
        self,
        app_name: str,
        session_id: str,
    ) -> None:
        existing = await self.session_service.get_session(
            app_name=app_name,
            user_id=self.user_id,
            session_id=session_id,
        )

        if existing is None:
            await self.session_service.create_session(
                app_name=app_name,
                user_id=self.user_id,
                session_id=session_id,
            )

    async def _run_agent(
        self,
        runner: Runner,
        app_name: str,
        session_id: str,
        prompt: str,
    ) -> str:
        """Execute one ADK agent request."""

        await self._ensure_session(app_name, session_id)

        message = types.Content(
            role="user",
            parts=[types.Part.from_text(text=prompt)],
        )

        final_text: str | None = None

        async for event in runner.run_async(
            user_id=self.user_id,
            session_id=session_id,
            new_message=message,
        ):
            if event.is_final_response() and event.content:
                final_text = "".join(
                    part.text or ""
                    for part in (event.content.parts or [])
                    if part.text
                )

        if not final_text or not final_text.strip():
            raise AIProviderError(
                f"Agent {app_name} returned no final response"
            )

        return final_text.strip()

    # -----------------------------------------------------
    # ERROR CLASSIFICATION
    # -----------------------------------------------------

    @staticmethod
    def _is_retryable_provider_error(
        error: BaseException,
    ) -> bool:
        """Identify transient provider failures."""

        transient_statuses = {408, 429, 500, 502, 503, 504}

        transient_names = (
            "timeout",
            "connection",
            "network",
            "ratelimit",
            "serviceunavailable",
            "internalserver",
            "gatewaytimeout",
        )

        transient_messages = (
            "connection refused",
            "connection reset",
            "connection error",
            "timed out",
            "timeout",
            "temporarily unavailable",
            "service unavailable",
            "rate limit",
            "too many requests",
            "gateway timeout",
        )

        current: BaseException | None = error
        visited: set[int] = set()

        while current is not None and id(current) not in visited:
            visited.add(id(current))

            status = (
                getattr(current, "status_code", None)
                or getattr(current, "code", None)
                or getattr(current, "status", None)
            )

            try:
                if (
                    status is not None
                    and int(status) in transient_statuses
                ):
                    return True
            except (TypeError, ValueError):
                pass

            name = type(current).__name__.lower()
            message = str(current).lower()

            if any(term in name for term in transient_names):
                return True

            if any(
                phrase in message
                for phrase in transient_messages
            ):
                return True

            if re.search(
                r"\b(408|429|500|502|503|504)\b",
                message,
            ):
                return True

            current = current.__cause__ or current.__context__

        return False

    # -----------------------------------------------------
    # GENERIC PROVIDER-AWARE EXECUTION
    # -----------------------------------------------------

    async def _run_with_fallback(
        self,
        role: str,
        prompt: str,
        session_prefix: str,
    ) -> tuple[str, str, bool]:
        """
        Execute an agent with configured provider fallback.

        Returns:
            response, successful_provider, fallback_used
        """

        providers = (
            ["gemini", "ollama"]
            if self.provider_mode == "auto"
            else [self.provider_mode]
        )

        started_at = time.perf_counter()
        last_error: BaseException | None = None

        for index, provider in enumerate(providers):
            runner = self.agent_runners.get(
                provider, {}
            ).get(role)

            if runner is None:
                raise AIProviderError(
                    f"{role} runner for {provider} is unavailable"
                )

            app_name = (
                f"{self.app_name}_{role}_{provider}"
            )

            # Each attempt has its own session. The complete interview
            # transcript is included in the prompt when required.
            session_id = (
                f"{session_prefix}_{provider}_{uuid.uuid4().hex}"
            )

            try:
                response = await self._run_agent(
                    runner,
                    app_name,
                    session_id,
                    prompt,
                )

                return response, provider, index > 0

            except Exception as error:
                last_error = error

                should_fallback = (
                    self.provider_mode == "auto"
                    and provider == "gemini"
                    and index == 0
                    and self._is_retryable_provider_error(error)
                )

                if not should_fallback:
                    raise AIProviderError(
                        f"{provider.capitalize()} {role} failed: {error}"
                    ) from error

                logger.warning(
                    "Gemini %s failed with a retryable error. "
                    "Falling back to Ollama. Error: %s",
                    role,
                    error,
                )

        raise AIProviderError(
            f"All configured {role} providers failed: {last_error}"
        ) from last_error

    # -----------------------------------------------------
    # INTERVIEWER
    # -----------------------------------------------------

    def _build_interview_context(self) -> str:
        """Build a transcript for provider-independent context."""

        if not self.interview_history:
            return "No previous interview conversation."

        lines = []

        for item in self.interview_history:
            lines.append(
                f"{item['role'].upper()}: {item['content']}"
            )

        return "\n\n".join(lines)


    def restore_interview(
        self,
        domain: str,
        experience: str,
        answers: list[dict],
        current_question: str,
    ) -> None:
        """Restore an interview transcript from persisted database data."""

        if not current_question:
            raise ValueError("Cannot restore interview without a current question.")

        self.interview_session_id = f"interview_{uuid.uuid4().hex}"
        self.interview_history = []

        # Restore the first question.
        if answers:
            self.interview_history.append({
                "role": "assistant",
                "content": answers[0]["question"],
            })

        # Restore candidate answers and subsequent interviewer questions.
        for index, answer in enumerate(answers):
            self.interview_history.append({
                "role": "candidate",
                "content": answer["candidate_answer"],
            })

            if index + 1 < len(answers):
                next_question = answers[index + 1]["question"]
            else:
                next_question = current_question

            self.interview_history.append({
                "role": "assistant",
                "content": next_question,
            })

        # A new interview with no submitted answers has only its first question.
        if not answers:
            self.interview_history.append({
                "role": "assistant",
                "content": current_question,
            })

        logger.info(
            "Interview transcript restored: domain=%s, experience=%s, answers=%d",
            domain,
            experience,
            len(answers),
        )


    async def start_interview(
        self,
        experience: str,
        domain: str,
    ) -> str:
        """Start a new interview with a unique session identifier."""

        self.interview_session_id = (
            f"interview_{uuid.uuid4().hex}"
        )

        self.interview_history = []

        prompt = f"""
Start a technical interview.

Candidate experience: {experience}
Interview domain: {domain}

Ask exactly one relevant interview question.
Do not provide its answer.
Ensure the question is complete.
""".strip()

        response, provider, fallback_used = (
            await self._run_with_fallback(
                role="interviewer",
                prompt=prompt,
                session_prefix=self.interview_session_id,
            )
        )

        self.interview_history.append(
            {"role": "assistant", "content": response}
        )

        logger.info(
            "Interview started using provider=%s fallback=%s",
            provider,
            fallback_used,
        )

        return response

    async def continue_interview(
        self,
        candidate_answer: str,
    ) -> str:
        """Submit an answer and request the next interview question."""

        if not self.interview_session_id:
            raise AIProviderError(
                "No active interview. Call start_interview first."
            )

        self.interview_history.append(
            {"role": "candidate", "content": candidate_answer}
        )

        transcript = self._build_interview_context()

        prompt = f"""
Continue the existing technical interview.

Previous conversation:
{transcript}

The candidate has just submitted their latest answer.

Instructions:
1. Acknowledge the answer briefly.
2. Ask exactly one relevant follow-up interview question.
3. Adjust difficulty according to the conversation.
4. Do not reveal the answer.
5. Do not repeat a previously asked question.
6. Ensure your response and question are complete.
""".strip()

        try:
            response, provider, fallback_used = (
                await self._run_with_fallback(
                    role="interviewer",
                    prompt=prompt,
                    session_prefix=self.interview_session_id,
                )
            )

            self.interview_history.append(
                {"role": "assistant", "content": response}
            )

            logger.info(
                "Interview continued using provider=%s fallback=%s",
                provider,
                fallback_used,
            )

            return response

        except Exception:
            # Do not leave an uncommitted candidate answer in history.
            self.interview_history.pop()
            raise

    # -----------------------------------------------------
    # EVALUATOR
    # -----------------------------------------------------

    async def evaluate_answer_with_metadata(
        self,
        question: str,
        candidate_answer: str,
    ) -> ProviderResult:
        """Evaluate an answer and include provider/fallback metadata."""

        prompt = f"""
Evaluate the following interview response.

Interview question:
{question}

Candidate answer:
{candidate_answer}

Evaluate objectively and return the required structured evaluation.
""".strip()

        providers = (
            ["gemini", "ollama"]
            if self.provider_mode == "auto"
            else [self.provider_mode]
        )

        started_at = time.perf_counter()
        last_error: BaseException | None = None

        for index, provider in enumerate(providers):
            runner = self.evaluator_runners.get(provider)

            if runner is None:
                raise AIProviderError(
                    f"Evaluator runner for provider '{provider}' "
                    "is unavailable"
                )

            session_id = f"evaluation_{uuid.uuid4().hex}"
            app_name = (
                f"{self.app_name}_evaluator_{provider}"
            )

            try:
                raw_result = await self._run_agent(
                    runner,
                    app_name,
                    session_id,
                    prompt,
                )

                evaluation = (
                    InterviewEvaluation.model_validate_json(
                        raw_result
                    )
                )

                model = (
                    os.getenv(
                        "GEMINI_MODEL",
                        "gemini-3.5-flash",
                    )
                    if provider == "gemini"
                    else os.getenv(
                        "OLLAMA_MODEL",
                        "qwen3:8b",
                    )
                )

                result = ProviderResult(
                    provider=provider,
                    model=model,
                    fallback_used=(
                        provider == "ollama" and index > 0
                    ),
                    latency_seconds=round(
                        time.perf_counter() - started_at,
                        2,
                    ),
                    evaluation=evaluation,
                )

                self.last_evaluation_result = result
                return result

            except Exception as error:
                last_error = error

                should_fallback = (
                    self.provider_mode == "auto"
                    and provider == "gemini"
                    and index == 0
                    and self._is_retryable_provider_error(error)
                )

                if not should_fallback:
                    raise AIProviderError(
                        f"{provider.capitalize()} evaluation failed: "
                        f"{error}"
                    ) from error

                logger.warning(
                    "Gemini evaluator failed with a retryable error. "
                    "Falling back to local Ollama. Error: %s",
                    error,
                )

        raise AIProviderError(
            f"All configured evaluation providers failed: {last_error}"
        ) from last_error

    async def evaluate_answer(
        self,
        question: str,
        candidate_answer: str,
    ) -> InterviewEvaluation:
        """Backward-compatible method returning only evaluation."""

        result = await self.evaluate_answer_with_metadata(
            question,
            candidate_answer,
        )

        return result.evaluation

    # -----------------------------------------------------
    # COACH
    # -----------------------------------------------------

    async def generate_coaching(
        self,
        question: str,
        candidate_answer: str,
        evaluation: InterviewEvaluation,
    ) -> InterviewCoachFeedback:
        """Generate structured coaching with provider fallback."""

        prompt = f"""
Create a personalized improvement plan.

Interview question:
{question}

Candidate answer:
{candidate_answer}

Evaluation:
{evaluation.model_dump_json(indent=2)}

Use the evaluation to generate practical,
experience-appropriate recommendations.

Return the complete structured coaching response.
""".strip()

        result, provider, fallback_used = (
            await self._run_with_fallback(
                role="coach",
                prompt=prompt,
                session_prefix=f"coach_{uuid.uuid4().hex}",
            )
        )

        feedback = InterviewCoachFeedback.model_validate_json(
            result
        )

        logger.info(
            "Coaching generated using provider=%s fallback=%s",
            provider,
            fallback_used,
        )

        return feedback



    # -----------------------------------------------------
    # PREPARATION ROADMAP PLANNER
    # -----------------------------------------------------

    async def generate_preparation_roadmap(
        self,
        domain: str,
        target_role: str,
        experience: str,
        duration_weeks: int,
        weekly_hours: int,
    ) -> PreparationRoadmap:
        """Generate a structured preparation roadmap with provider fallback."""

        prompt = f"""
Create a personalized technical interview preparation roadmap.

Candidate profile:
- Technical domain: {domain}
- Target job role: {target_role}
- Experience: {experience}
- Preparation duration: {duration_weeks} weeks
- Available study hours per week: {weekly_hours}

Requirements:

1. Generate exactly {duration_weeks} weekly plans.
2. Arrange topics from fundamentals to advanced concepts.
3. Prioritize skills relevant to the target job role.
4. Account for the candidate's experience.
5. Respect the available {weekly_hours} study hours per week.
6. Include practical learning activities and coding exercises.
7. Include interview preparation tasks.
8. Define a measurable checkpoint for every week.
9. Include revision and mock interview preparation where appropriate.

Return a complete structured roadmap containing:
- Domain
- Target role
- Experience
- Duration
- Weekly study hours
- Roadmap summary
- Learning outcomes
- Weekly plans

Each weekly plan must contain:
- Week number
- Title
- Goal
- Topics
- Learning activities
- Practice tasks
- Checkpoint

Ensure the weekly plans are sequential and cover the complete duration.
""".strip()

        result, provider, fallback_used = (
            await self._run_with_fallback(
                role="planner",
                prompt=prompt,
                session_prefix=f"planner_{uuid.uuid4().hex}",
            )
        )

        roadmap = PreparationRoadmap.model_validate_json(result)

        if (
            roadmap.domain != domain
            or roadmap.target_role != target_role
            or roadmap.experience != experience
            or roadmap.duration_weeks != duration_weeks
            or roadmap.weekly_hours != weekly_hours
        ):
            raise ValueError(
                "Generated roadmap does not match the requested parameters."
            )

        logger.info(
            "Preparation roadmap generated using %s. Fallback used: %s",
            provider,
            fallback_used,
        )

        return roadmap


    # -----------------------------------------------------
    # GUIDED LEARNING - LESSON GENERATION
    # -----------------------------------------------------

    async def generate_learning_lesson(
        self,
        domain: str,
        target_role: str,
        experience: str,
        topic_name: str,
        learning_context: str = "",
    ) -> LearningLessonPlan:
        """Generate structured learning content using the Tutor Agent."""

        prompt = f"""
Create a structured technical lesson for Guided Learning.

Candidate profile:
- Domain: {domain}
- Target role: {target_role}
- Experience: {experience}

Selected topic:
{topic_name}

Additional learning context:
{learning_context or "No additional context provided."}

Requirements:

1. Teach only the selected topic.
2. Adapt explanations to candidate experience.
3. Break the topic into logically ordered lessons.
4. Explain concepts clearly.
5. Include practical examples and relevant code.
6. Explain real-world applications.
7. Include important takeaways.
8. Generate practice questions for every lesson.
9. Include expected answers and useful hints.
10. Do not omit important fundamentals.
11. Avoid unrelated topics.

Return a complete structured lesson plan.
""".strip()

        result, provider, fallback_used = (
            await self._run_with_fallback(
                role="tutor",
                prompt=prompt,
                session_prefix=f"tutor_{uuid.uuid4().hex}",
            )
        )

        lesson_plan = LearningLessonPlan.model_validate_json(result)

        def normalize_topic(value: str) -> str:
            return re.sub(
                r"[^a-z0-9]+",
                " ",
                value.casefold()
            ).strip()

        requested_topic = normalize_topic(topic_name)
        generated_topic = normalize_topic(lesson_plan.topic_name)

        if requested_topic != generated_topic:
            raise ValueError(
                f"Generated lesson topic mismatch. "
                f"Requested: {topic_name}. "
                f"Generated: {lesson_plan.topic_name}"
            )

        # Preserve the original roadmap topic name.
        lesson_plan.topic_name = topic_name

        logger.info(
            "Learning lesson generated using provider=%s fallback=%s",
            provider,
            fallback_used,
        )

        return lesson_plan

    # -----------------------------------------------------
    # GUIDED LEARNING - ANSWER ASSESSMENT
    # -----------------------------------------------------

    async def assess_learning_answer(
        self,
        topic_name: str,
        question: str,
        expected_answer: str,
        learner_answer: str,
    ) -> LearningAssessment:
        """Evaluate a learner's practice answer."""

        prompt = f"""
Evaluate the learner's technical understanding.

Topic:
{topic_name}

Practice question:
{question}

Expected answer:
{expected_answer}

Learner's answer:
{learner_answer}

Evaluation requirements:

1. Score the answer from 0 to 10.
2. Evaluate technical accuracy.
3. Identify correctly explained concepts.
4. Identify missing or incorrect information.
5. Accept technically valid alternative explanations.
6. Provide specific improvement suggestions.
7. Be objective and constructive.

Return the complete structured assessment.
""".strip()

        result, provider, fallback_used = (
            await self._run_with_fallback(
                role="tutor_assessor",
                prompt=prompt,
                session_prefix=f"tutor_assessment_{uuid.uuid4().hex}",
            )
        )

        assessment = LearningAssessment.model_validate_json(result)

        logger.info(
            "Learning answer assessed using provider=%s fallback=%s",
            provider,
            fallback_used,
        )

        return assessment


    # -----------------------------------------------------
    # CLEANUP
    # -----------------------------------------------------

    async def close(self) -> None:
        """Close all unique ADK runners."""

        unique_runners = {
            id(runner): runner
            for provider_runners in self.agent_runners.values()
            for runner in provider_runners.values()
        }

        for runner in unique_runners.values():
            close_method = getattr(runner, "close", None)

            if close_method is None:
                continue

            result = close_method()

            if hasattr(result, "__await__"):
                await result

            logger.info("Runner closed.")
