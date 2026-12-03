from datetime import date

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.horoscope import Horoscope


def get_latest_horoscopes(db: Session) -> list[Horoscope]:
    latest_records = (
        select(
            Horoscope.id,
            func.row_number()
            .over(
                partition_by=Horoscope.sign,
                order_by=Horoscope.date.desc(),
            )
            .label("row_number"),
        )
        .subquery()
    )

    statement = (
        select(Horoscope)
        .join(latest_records, Horoscope.id == latest_records.c.id)
        .where(latest_records.c.row_number == 1)
        .order_by(Horoscope.sign)
    )

    return list(db.scalars(statement).all())


def get_latest_horoscope_by_sign(
    db: Session,
    sign: str,
) -> Horoscope | None:
    statement = (
        select(Horoscope)
        .where(Horoscope.sign == sign)
        .order_by(Horoscope.date.desc())
        .limit(1)
    )

    return db.scalars(statement).first()

def create_horoscope(
    db: Session,
    *,
    sign: str,
    horoscope_date: date,
    content: dict[str, str],
    model: str | None = None,
    prompt_version: str | None = None,
) -> Horoscope | None:
    """Create a horoscope unless one already exists for the sign and date."""

    statement = (
        insert(Horoscope)
        .values(
            sign=sign,
            date=horoscope_date,
            content=content,
            model=model,
            prompt_version=prompt_version,
        )
        .on_conflict_do_nothing(
            constraint="uq_horoscopes_sign_date",
        )
        .returning(Horoscope)
    )

    return db.scalars(statement).one_or_none()


def get_horoscope_by_sign_and_date(
    db: Session,
    sign: str,
    horoscope_date: date,
) -> Horoscope | None:
    statement = select(Horoscope).where(
        Horoscope.sign == sign,
        Horoscope.date == horoscope_date,
    )

    return db.scalars(statement).first()
