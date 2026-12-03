import json
from datetime import date

from app.models.horoscope import Horoscope
from app.services.generation import (
    ZODIAC_SIGNS,
    generate_daily_horoscopes,
)


class FakeLLMClient:
    def __init__(self):
        self.calls = []

    def generate_text(self, prompt: str) -> str:
        self.calls.append(prompt)

        return json.dumps(
            {
                "general": "A day for new perspectives.",
                "love": "Open communication brings connection.",
                "work": "Planning supports steady progress.",
                "wellbeing": "Make time for rest.",
            }
        )


def test_generate_daily_horoscopes_creates_all_signs(db_session):
    client = FakeLLMClient()
    horoscope_date = date(2026, 12, 4)

    result = generate_daily_horoscopes(
        db=db_session,
        horoscope_date=horoscope_date,
        llm_client=client,
    )

    records = (
        db_session.query(Horoscope)
        .filter(Horoscope.date == horoscope_date)
        .all()
    )

    assert result.generated == 12
    assert result.skipped == 0
    assert result.failed == 0
    assert result.errors == {}

    assert len(client.calls) == 12
    assert len(records) == 12
    assert {record.sign for record in records} == set(ZODIAC_SIGNS)


def test_generate_daily_horoscopes_skips_existing_records(db_session):
    horoscope_date = date(2026, 12, 4)

    existing = Horoscope(
        sign="aries",
        date=horoscope_date,
        content={
            "general": "Existing general.",
            "love": "Existing love.",
            "work": "Existing work.",
            "wellbeing": "Existing wellbeing.",
        },
    )

    db_session.add(existing)
    db_session.commit()

    client = FakeLLMClient()

    result = generate_daily_horoscopes(
        db=db_session,
        horoscope_date=horoscope_date,
        llm_client=client,
    )

    assert result.generated == 11
    assert result.skipped == 1
    assert result.failed == 0
    assert len(client.calls) == 11

    stored = (
        db_session.query(Horoscope)
        .filter(
            Horoscope.sign == "aries",
            Horoscope.date == horoscope_date,
        )
        .one()
    )

    assert stored.content["general"] == "Existing general."


def test_generate_daily_horoscopes_continues_after_failure(db_session):
    class FailingLLMClient:
        def __init__(self):
            self.calls = 0

        def generate_text(self, prompt: str) -> str:
            self.calls += 1

            if self.calls == 3:
                raise RuntimeError("Simulated provider failure")

            return json.dumps(
                {
                    "general": "General forecast.",
                    "love": "Love forecast.",
                    "work": "Work forecast.",
                    "wellbeing": "Wellbeing forecast.",
                }
            )

    client = FailingLLMClient()
    horoscope_date = date(2026, 12, 4)

    result = generate_daily_horoscopes(
        db=db_session,
        horoscope_date=horoscope_date,
        llm_client=client,
    )

    records = (
        db_session.query(Horoscope)
        .filter(Horoscope.date == horoscope_date)
        .all()
    )

    assert result.generated == 11
    assert result.skipped == 0
    assert result.failed == 1
    assert result.errors == {
        "gemini": "Simulated provider failure",
    }

    assert len(records) == 11
    assert "gemini" not in {record.sign for record in records}