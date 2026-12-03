import logging
from dataclasses import dataclass, field
from datetime import date

from sqlalchemy.orm import Session

from app.core.config import settings
from app.llm.base import LLMClient
from app.llm.factory import get_llm_client
from app.prompts.horoscope import PROMPT_VERSION
from app.repositories import horoscope as horoscope_repository
from app.schemas.horoscope import ZodiacSign
from app.services.horoscope import generate_horoscope

logger = logging.getLogger(__name__)

ZODIAC_SIGNS: tuple[ZodiacSign, ...] = (
    "aries",
    "taurus",
    "gemini",
    "cancer",
    "leo",
    "virgo",
    "libra",
    "scorpio",
    "sagittarius",
    "capricorn",
    "aquarius",
    "pisces",
)


@dataclass
class GenerationResult:
    generated: int = 0
    skipped: int = 0
    failed: int = 0
    errors: dict[str, str] = field(default_factory=dict)


def generate_daily_horoscopes(
    db: Session,
    horoscope_date: date,
    language: str = "en",
    llm_client: LLMClient | None = None,
) -> GenerationResult:
    """Generate and persist the daily horoscope for every zodiac sign."""

    client = llm_client if llm_client is not None else get_llm_client()
    result = GenerationResult()

    for sign in ZODIAC_SIGNS:
        try:
            existing = horoscope_repository.get_horoscope_by_sign_and_date(
                db,
                sign,
                horoscope_date,
            )

            if existing is not None:
                result.skipped += 1
                logger.info(
                    "Skipping existing horoscope: sign=%s date=%s",
                    sign,
                    horoscope_date,
                )
                continue

            content = generate_horoscope(
                sign=sign,
                horoscope_date=horoscope_date,
                language=language,
                llm_client=client,
            )

            horoscope = horoscope_repository.create_horoscope(
                db,
                sign=sign,
                horoscope_date=horoscope_date,
                content=content.model_dump(),
                model=settings.llm_model,
                prompt_version=PROMPT_VERSION,
            )

            db.commit()

            if horoscope is None:
                result.skipped += 1
                logger.info(
                    "Horoscope already created by another process: "
                    "sign=%s date=%s",
                    sign,
                    horoscope_date,
                )
            else:
                result.generated += 1
                logger.info(
                    "Generated horoscope: sign=%s date=%s",
                    sign,
                    horoscope_date,
                )

        except Exception as exc:
            db.rollback()
            result.failed += 1
            result.errors[sign] = str(exc)

            logger.exception(
                "Failed to generate horoscope: sign=%s date=%s",
                sign,
                horoscope_date,
            )

    return result