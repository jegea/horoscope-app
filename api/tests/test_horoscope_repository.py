from datetime import date

from app.models.horoscope import Horoscope
from app.repositories.horoscope import create_horoscope


def test_create_horoscope_persists_record(db_session):
    content = {
        "general": "A day for new perspectives.",
        "love": "Open communication brings connection.",
        "work": "Planning supports steady progress.",
        "wellbeing": "Make time for rest.",
    }

    result = create_horoscope(
        db_session,
        sign="aries",
        horoscope_date=date(2026, 12, 3),
        content=content,
        model="test-model",
        prompt_version="horoscope-v1",
    )

    assert isinstance(result, Horoscope)
    assert result.id is not None
    assert result.id.version == 7
    assert result.sign == "aries"
    assert result.date == date(2026, 12, 3)
    assert result.content == content
    assert result.model == "test-model"
    assert result.prompt_version == "horoscope-v1"


def test_create_horoscope_ignores_duplicate(db_session):
    horoscope_date = date(2026, 12, 3)

    original_content = {
        "general": "Original forecast.",
        "love": "Original love forecast.",
        "work": "Original work forecast.",
        "wellbeing": "Original wellbeing forecast.",
    }

    duplicate_content = {
        "general": "Replacement forecast.",
        "love": "Replacement love forecast.",
        "work": "Replacement work forecast.",
        "wellbeing": "Replacement wellbeing forecast.",
    }

    first_result = create_horoscope(
        db_session,
        sign="aries",
        horoscope_date=horoscope_date,
        content=original_content,
    )

    second_result = create_horoscope(
        db_session,
        sign="aries",
        horoscope_date=horoscope_date,
        content=duplicate_content,
    )

    assert first_result is not None
    assert second_result is None

    stored_horoscope = db_session.get(Horoscope, first_result.id)

    assert stored_horoscope is not None
    assert stored_horoscope.content == original_content