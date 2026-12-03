from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

ZodiacSign = Literal[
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
]


class HoroscopeContent(BaseModel):
    general: str
    love: str
    work: str
    wellbeing: str


class HoroscopeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    sign: ZodiacSign
    date: date
    content: HoroscopeContent
    model: str | None
    prompt_version: str | None
    created_at: datetime