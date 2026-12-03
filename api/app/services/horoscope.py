from datetime import date

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.llm.base import LLMClient
from app.llm.factory import get_llm_client
from app.models.horoscope import Horoscope
from app.prompts.horoscope import build_horoscope_prompt
from app.repositories import horoscope as horoscope_repository
from app.schemas.horoscope import HoroscopeContent, ZodiacSign


class HoroscopeGenerationError(Exception):
    """Raised when a horoscope cannot be generated or validated."""


def get_latest_horoscopes(db: Session) -> list[Horoscope]:
    return horoscope_repository.get_latest_horoscopes(db)


def get_latest_horoscope_by_sign(
    db: Session,
    sign: str,
) -> Horoscope | None:
    return horoscope_repository.get_latest_horoscope_by_sign(db, sign)


def generate_horoscope(
    sign: ZodiacSign,
    horoscope_date: date,
    language: str = "en",
    llm_client: LLMClient | None = None,
) -> HoroscopeContent:
    """Generate and validate a horoscope without persisting it."""

    prompt = build_horoscope_prompt(
        sign=sign,
        horoscope_date=horoscope_date,
        language=language,
    )

    client = llm_client if llm_client is not None else get_llm_client()
    response = client.generate_text(prompt)

    try:
        return HoroscopeContent.model_validate_json(response)
    except ValidationError as exc:
        raise HoroscopeGenerationError(
            "The LLM returned an invalid horoscope response."
        ) from exc
