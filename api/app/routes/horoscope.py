from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.horoscope import HoroscopeResponse, ZodiacSign
from app.services import horoscope as horoscope_service

router = APIRouter(prefix="/horoscopes", tags=["Horoscopes"])


@router.get(
    "",
    response_model=list[HoroscopeResponse],
)
def get_latest_horoscopes(
    db: Session = Depends(get_db),
) -> list[HoroscopeResponse]:
    return horoscope_service.get_latest_horoscopes(db)


@router.get(
    "/{sign}",
    response_model=HoroscopeResponse,
)
def get_latest_horoscope_by_sign(
    sign: ZodiacSign,
    db: Session = Depends(get_db),
) -> HoroscopeResponse:
    horoscope = horoscope_service.get_latest_horoscope_by_sign(db, sign)

    if horoscope is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No horoscope found for sign '{sign}'.",
        )

    return horoscope
