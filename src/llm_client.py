
import os
import time
import logging

from src.monitoring import provider_event

from google import genai
from google.genai import types

from config import (
    GEMINI_MODEL,
    GENERATION_TEMPERATURE,
    MAX_OUTPUT_TOKENS
)


logger = logging.getLogger("uvicorn.error")


class LLMError(RuntimeError):
    pass


class GeminiClient:

    def __init__(self, model=None):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise LLMError(
                "GEMINI_API_KEY is not configured."
            )

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=15000,
                retry_options=types.HttpRetryOptions(
                    attempts=1
                )
            )
        )

        self.model = (
            model
            or os.getenv("GEMINI_MODEL")
            or GEMINI_MODEL
        )

        self.fallback_model = os.getenv(
            "GEMINI_FALLBACK_MODEL",
            "gemini-2.5-flash"
        )

        self.calls = 0
        self.input_tokens = 0
        self.output_tokens = 0

    def generate(
        self,
        prompt,
        schema,
        system_instruction,
        retries=1
    ):

        models = list(dict.fromkeys([
            self.model,
            self.fallback_model
        ]))

        last_error = None

        for attempt, model in enumerate(models):

            start = time.perf_counter()

            try:

                self.calls += 1

                logger.info(
                    "Gemini request: model=%s stage=%s",
                    model,
                    schema.__name__
                )

                response = self.client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=GENERATION_TEMPERATURE,
                        max_output_tokens=MAX_OUTPUT_TOKENS,
                        response_mime_type="application/json",
                        response_schema=schema
                    )
                )

                usage = response.usage_metadata

                if usage:

                    self.input_tokens += (
                        usage.prompt_token_count or 0
                    )

                    self.output_tokens += (
                        usage.candidates_token_count or 0
                    )

                if response.parsed is not None:

                    if isinstance(response.parsed, schema):
                        result = response.parsed
                    else:
                        result = schema.model_validate(
                            response.parsed
                        )

                elif response.text:

                    result = schema.model_validate_json(
                        response.text
                    )

                else:
                    raise LLMError("Empty model response.")

                logger.info(
                    "Gemini completed: model=%s stage=%s time=%.2fs",
                    model,
                    schema.__name__,
                    time.perf_counter() - start
                )

                provider_event("success", time.perf_counter() - start, fallback=attempt > 0, recovered=attempt > 0)
                return result

            except Exception as error:

                last_error = error

                code = getattr(error, "code", None)

                temporary = (
                    code in {408, 429, 500, 502, 503, 504}
                    or isinstance(error, TimeoutError)
                    or "timeout" in str(error).lower()
                    or "timed out" in str(error).lower()
                )

                logger.warning(
                    "Gemini failed: model=%s stage=%s code=%s time=%.2fs",
                    model,
                    schema.__name__,
                    code,
                    time.perf_counter() - start
                )

                telemetry_code = code
                if telemetry_code is None and (isinstance(error, TimeoutError) or "timeout" in str(error).lower() or "timed out" in str(error).lower()):
                    telemetry_code = 408
                provider_event("failure", time.perf_counter() - start, fallback=attempt > 0, code=telemetry_code)

                if not temporary:

                    raise LLMError(
                        f"Generation failed: {type(error).__name__}: {error}"
                    ) from error

        raise LLMError(
            "Gemini service temporarily unavailable. "
            "Primary and fallback requests failed."
        ) from last_error

    def usage(self):

        return {
            "api_calls": self.calls,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens
        }
