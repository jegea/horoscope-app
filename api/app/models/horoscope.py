from datetime import date, datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, Date, DateTime, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from uuid6 import uuid7

from app.core.database import Base


class Horoscope(Base):
    __tablename__ = "horoscopes"

    __table_args__ = (
        UniqueConstraint("sign", "date", name="uq_horoscopes_sign_date"),
        CheckConstraint(
            "sign IN ('aries', 'taurus', 'gemini', 'cancer', "
            "'leo', 'virgo', 'libra', 'scorpio', 'sagittarius', "
            "'capricorn', 'aquarius', 'pisces')",
            name="ck_horoscopes_valid_sign",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )

    sign: Mapped[str] = mapped_column(String(20), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    content: Mapped[dict] = mapped_column(JSONB, nullable=False)

    model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    prompt_version: Mapped[str | None] = mapped_column(String(50), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )