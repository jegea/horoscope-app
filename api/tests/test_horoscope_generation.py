import json
from datetime import date

import pytest

from app.schemas.horoscope import HoroscopeContent
from app.services.horoscope import (
    HoroscopeGenerationError,
    generate_horoscope,
)


class FakeLLMClient:
    def __init__(self, response: str):
        self.response = response
        self.prompt = None

    def generate_text(self, prompt: str) -> str:
        self.prompt = prompt
        return self.response


@pytest.fixture
def valid_response():
    return json.dumps(
        {
            "general": "A day for thoughtful decisions and new perspectives.",
            "love": "Open communication can strengthen your relationships.",
            "work": "Careful planning helps you make steady progress.",
            "wellbeing": "Balance activity with moments of rest.",
        }
    )


def test_generate_horoscope_returns_validated_content(valid_response):
    client = FakeLLMClient(valid_response)

    result = generate_horoscope(
        sign="aries",
        horoscope_date=date(2026, 12, 3),
        language="en",
        llm_client=client,
    )

    assert isinstance(result, HoroscopeContent)
    assert result.general == (
        "A day for thoughtful decisions and new perspectives."
    )
    assert result.love == (
        "Open communication can strengthen your relationships."
    )
    assert result.work == (
        "Careful planning helps you make steady progress."
    )
    assert result.wellbeing == (
        "Balance activity with moments of rest."
    )

    assert "Aries" in client.prompt
    assert "2026-12-03" in client.prompt
    assert "Write the entire horoscope in English." in client.prompt


def test_generate_horoscope_rejects_invalid_json():
    client = FakeLLMClient("This is not valid JSON")

    with pytest.raises(
        HoroscopeGenerationError,
        match="invalid horoscope response",
    ):
        generate_horoscope(
            sign="aries",
            horoscope_date=date(2026, 12, 3),
            llm_client=client,
        )


def test_generate_horoscope_rejects_incomplete_content():
    client = FakeLLMClient(
        json.dumps(
            {
                "general": "General forecast",
                "love": "Love forecast",
            }
        )
    )

    with pytest.raises(
        HoroscopeGenerationError,
        match="invalid horoscope response",
    ):
        generate_horoscope(
            sign="aries",
            horoscope_date=date(2026, 12, 3),
            llm_client=client,
        )


def test_generate_horoscope_rejects_unsupported_language():
    client = FakeLLMClient("{}")

    with pytest.raises(
        ValueError,
        match="Unsupported language",
    ):
        generate_horoscope(
            sign="aries",
            horoscope_date=date(2026, 12, 3),
            language="fr",
            llm_client=client,
        )
