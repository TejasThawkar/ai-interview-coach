
import os
import time
import logging

import requests
from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.schemas import (
    InterviewEvaluation,
    ProviderResult,
    TextProviderResult,
)

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


class AIProviderError(Exception):
    """Raised when an AI provider cannot complete a request."""


class AIProviderService:

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")

        self.gemini_model = os.getenv(
            "GEMINI_MODEL", "gemini-3.5-flash"
        )

        self.ollama_model = os.getenv(
            "OLLAMA_MODEL", "qwen3:8b"
        )

        self.ollama_url = os.getenv(
            "OLLAMA_BASE_URL", "http://localhost:11434"
        )

        self.default_provider = os.getenv(
            "AI_PROVIDER", "auto"
        ).lower()

        if self.default_provider not in ("auto", "gemini", "ollama"):
            raise ValueError("AI_PROVIDER must be auto, gemini or ollama")

        if self.default_provider in ("auto", "gemini") and not self.api_key:
            raise ValueError("GEMINI_API_KEY is missing")

        self.gemini = None

        if self.api_key:
            self.gemini = genai.Client(
                api_key=self.api_key,
                http_options=types.HttpOptions(timeout=60000)
            )

    @staticmethod
    def is_retryable(error):
        """Only transient errors qualify for automatic fallback."""

        status = (
            getattr(error, "code", None)
            or getattr(error, "status_code", None)
        )

        try:
            status = int(status) if status is not None else None
        except (TypeError, ValueError):
            status = None

        if status in (408, 429, 500, 502, 503, 504):
            return True

        if isinstance(
            error,
            (
                requests.exceptions.Timeout,
                requests.exceptions.ConnectionError,
            )
        ):
            return True

        error_name = type(error).__name__.lower()

        return any(
            term in error_name
            for term in ("timeout", "connection", "network")
        )

    @staticmethod
    def validate_evaluation(data):
        """Validate provider output against our common schema."""

        if isinstance(data, InterviewEvaluation):
            return data

        return InterviewEvaluation.model_validate(data)

    def generate_with_gemini(self, prompt):
        if not self.gemini:
            raise AIProviderError("Gemini client is not configured")

        response = self.gemini.models.generate_content(
            model=self.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=InterviewEvaluation,
                temperature=0.2,
                max_output_tokens=1000
            )
        )

        if response.parsed is not None:
            return self.validate_evaluation(response.parsed)

        if response.text:
            return InterviewEvaluation.model_validate_json(response.text)

        raise AIProviderError("Gemini returned an empty response")

    def generate_with_ollama(self, prompt):
        response = requests.post(
            f"{self.ollama_url}/api/generate",
            json={
                "model": self.ollama_model,
                "prompt": prompt,
                "stream": False,
                "format": InterviewEvaluation.model_json_schema(),
                "options": {
                    "temperature": 0.2
                }
            },
            timeout=180
        )

        if not response.ok:
            print("\n========== OLLAMA HTTP ERROR ==========")
            print("Status:", response.status_code)
            print("Error:", response.text[:5000])
            print("=======================================\n")

        response.raise_for_status()

        result = response.json()
        raw_output = result.get("response")

        if not raw_output:
            raise AIProviderError("Ollama returned an empty response")

        return InterviewEvaluation.model_validate_json(raw_output)


    def generate_text_with_gemini(self, prompt: str) -> str:
        """Generate a plain-text response using Gemini."""

        if not self.gemini:
            raise AIProviderError("Gemini client is not configured")

        response = self.gemini.models.generate_content(
            model=self.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=3000,
            ),
        )

        if not response.text or not response.text.strip():
            raise AIProviderError("Gemini returned an empty response")

        return response.text.strip()

    def generate_text_with_ollama(self, prompt: str) -> str:
        """Generate a plain-text response using local Ollama."""

        response = requests.post(
            f"{self.ollama_url}/api/generate",
            json={
                "model": self.ollama_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "num_predict": 3000,
                },
            },
            timeout=180,
        )

        if not response.ok:
            logger.error(
                "Ollama API failed. Status: %s | Response: %s",
                response.status_code,
                response.text[:5000],
            )

        response.raise_for_status()

        result = response.json()
        generated_text = result.get("response")

        if not generated_text or not generated_text.strip():
            raise AIProviderError("Ollama returned an empty response")

        return generated_text.strip()

    def generate_text(
        self,
        prompt: str,
        provider: str | None = None,
    ) -> TextProviderResult:
        """Generate plain text with configured provider fallback."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        selected_provider = (
            provider or self.default_provider
        ).lower()

        if selected_provider not in ("auto", "gemini", "ollama"):
            raise ValueError(
                "Provider must be auto, gemini or ollama"
            )

        start_time = time.perf_counter()

        def build_result(
            text: str,
            provider_name: str,
            model: str,
            fallback_used: bool,
        ) -> TextProviderResult:
            return TextProviderResult(
                provider=provider_name,
                model=model,
                fallback_used=fallback_used,
                latency_seconds=round(
                    time.perf_counter() - start_time, 2
                ),
                text=text,
            )

        if selected_provider == "ollama":
            try:
                text = self.generate_text_with_ollama(prompt)
                return build_result(
                    text, "ollama", self.ollama_model, False
                )
            except Exception as error:
                raise AIProviderError(
                    f"Ollama text generation failed: {error}"
                ) from error

        try:
            text = self.generate_text_with_gemini(prompt)
            return build_result(
                text, "gemini", self.gemini_model, False
            )

        except Exception as error:
            if selected_provider == "gemini":
                raise AIProviderError(
                    f"Gemini text generation failed: {error}"
                ) from error

            if not self.is_retryable(error):
                raise AIProviderError(
                    f"Gemini text generation failed with a "
                    f"non-retryable error: {error}"
                ) from error

            logger.warning(
                "Gemini text generation temporarily unavailable. "
                "Switching to Ollama. Error: %s",
                error,
            )

        try:
            text = self.generate_text_with_ollama(prompt)

            return build_result(
                text, "ollama", self.ollama_model, True
            )

        except Exception as error:
            raise AIProviderError(
                f"Both providers failed during text generation. "
                f"Ollama error: {error}"
            ) from error



    def generate_evaluation(self, prompt, provider=None):
        selected_provider = (
            provider or self.default_provider
        ).lower()

        if selected_provider not in ("auto", "gemini", "ollama"):
            raise ValueError("Provider must be auto, gemini or ollama")

        start_time = time.perf_counter()

        if selected_provider == "ollama":
            try:
                evaluation = self.generate_with_ollama(prompt)

                return self._build_result(
                    evaluation, "ollama", self.ollama_model,
                    False, start_time
                )

            except Exception as error:
                raise AIProviderError(
                    f"Ollama generation failed: {error}"
                ) from error

        try:
            evaluation = self.generate_with_gemini(prompt)

            return self._build_result(
                evaluation, "gemini", self.gemini_model,
                False, start_time
            )

        except Exception as error:

            if selected_provider == "gemini":
                raise AIProviderError(
                    f"Gemini generation failed: {error}"
                ) from error

            if not self.is_retryable(error):
                raise AIProviderError(
                    f"Gemini failed with a non-retryable error: {error}"
                ) from error

            logger.warning(
                "Gemini temporarily unavailable. "
                "Switching to local Ollama. Error: %s",
                error
            )

        try:
            evaluation = self.generate_with_ollama(prompt)

            return self._build_result(
                evaluation, "ollama", self.ollama_model,
                True, start_time
            )

        except Exception as error:
            raise AIProviderError(
                f"Both providers failed. Ollama error: {error}"
            ) from error

    @staticmethod
    def _build_result(
        evaluation, provider, model, fallback_used, start_time
    ):
        latency = time.perf_counter() - start_time

        return ProviderResult(
            provider=provider,
            model=model,
            fallback_used=fallback_used,
            latency_seconds=round(latency, 2),
            evaluation=evaluation
        )

    def close(self):
        if self.gemini:
            self.gemini.close()
