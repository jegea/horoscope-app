from app.core.config import settings
from app.llm.base import LLMClient
from app.llm.providers.openrouter import OpenRouterClient


def get_llm_client() -> LLMClient:
    """Return the configured LLM provider client."""

    provider = settings.llm_provider.lower()

    if provider == "openrouter":
        return OpenRouterClient()

    raise ValueError(f"Unsupported LLM provider: {provider}")
