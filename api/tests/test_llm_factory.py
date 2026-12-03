import pytest

from app.llm.factory import get_llm_client
from app.llm.providers.openrouter import OpenRouterClient


def test_get_llm_client_returns_openrouter_client(monkeypatch):
    monkeypatch.setattr(
        "app.llm.factory.settings.llm_provider",
        "openrouter",
    )

    client = get_llm_client()

    assert isinstance(client, OpenRouterClient)
    assert callable(getattr(client, "generate_text", None))


def test_get_llm_client_rejects_unsupported_provider(monkeypatch):
    monkeypatch.setattr(
        "app.llm.factory.settings.llm_provider",
        "unsupported",
    )

    with pytest.raises(
        ValueError,
        match="Unsupported LLM provider: unsupported",
    ):
        get_llm_client()
