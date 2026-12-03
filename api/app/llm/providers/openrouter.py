import httpx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class OpenRouterError(Exception):
    """Raised when an OpenRouter request fails."""


class OpenRouterClient:
    """OpenRouter implementation of the LLM client interface."""

    def generate_text(self, prompt: str) -> str:
        if not settings.openrouter_api_key:
            raise OpenRouterError(
                "OpenRouter API key is not configured."
            )

        payload = {
            "model": settings.llm_model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        }

        headers = {
            "Authorization": f"Bearer {settings.openrouter_api_key}",
            "Content-Type": "application/json",
        }

        try:
            response = httpx.post(
                OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=60.0,
            )
            response.raise_for_status()

        except httpx.HTTPStatusError as exc:
            try:
                error_data = exc.response.json().get("error", {})
            except (ValueError, AttributeError):
                error_data = {}

            metadata = error_data.get("metadata", {})
            provider = metadata.get("provider_name", "unknown")
            detail = metadata.get("raw") or error_data.get(
                "message", "Unknown error"
            )

            logger.warning(
                "OpenRouter request failed: status=%s provider=%s detail=%s",
                exc.response.status_code,
                provider,
                detail,
            )

            raise OpenRouterError(
                f"OpenRouter returned HTTP {exc.response.status_code}: "
                f"{detail}"
            ) from exc

        except httpx.RequestError as exc:
            logger.exception("Could not connect to OpenRouter.")
            raise OpenRouterError(
                "Could not connect to OpenRouter."
            ) from exc

        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            logger.exception(
                "OpenRouter returned an unexpected response."
            )
            raise OpenRouterError(
                "OpenRouter returned an unexpected response."
            ) from exc

        if not isinstance(content, str) or not content.strip():
            logger.warning("OpenRouter returned an empty response.")
            raise OpenRouterError(
                "OpenRouter returned an empty response."
            )

        return content.strip()
