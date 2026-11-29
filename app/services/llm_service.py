import asyncio
import logging

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.config import settings


logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    """Raised when an LLM request fails."""


class LLMService:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

    async def generate_structured(
        self,
        prompt: str,
        response_schema: type[BaseModel],
    ) -> BaseModel:

        try:
            response = await asyncio.wait_for(
                self.client.aio.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.1,
                        response_mime_type="application/json",
                        response_schema=response_schema,
                    ),
                ),
                timeout=settings.REQUEST_TIMEOUT,
            )

            if not response.text:
                raise LLMServiceError(
                    "Empty response received from LLM"
                )

            return response_schema.model_validate_json(
                response.text
            )

        except TimeoutError as exc:
            logger.warning("LLM request timed out")

            raise LLMServiceError(
                "LLM request timed out"
            ) from exc

        except Exception as exc:
            logger.error(
                "LLM request failed: %s",
                type(exc).__name__,
            )

            raise LLMServiceError(
                "Unable to generate structured LLM response"
            ) from exc


llm_service = LLMService()