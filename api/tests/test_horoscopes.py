from datetime import date

from app.models.horoscope import Horoscope


def create_horoscope(
    db_session,
    sign: str,
    horoscope_date: date,
    general: str,
) -> Horoscope:
    horoscope = Horoscope(
        sign=sign,
        date=horoscope_date,
        content={
            "general": general,
            "love": "Love forecast",
            "work": "Work forecast",
            "wellbeing": "Wellbeing forecast",
        },
        model="test-model",
        prompt_version="test-v1",
    )

    db_session.add(horoscope)
    db_session.flush()

    return horoscope


def test_get_latest_horoscopes_returns_latest_record_per_sign(client, db_session):
    create_horoscope(
        db_session,
        "aries",
        date(2026, 11, 23),
        "Older Aries horoscope",
    )
    create_horoscope(
        db_session,
        "aries",
        date(2026, 11, 25),
        "Latest Aries horoscope",
    )
    create_horoscope(
        db_session,
        "taurus",
        date(2026, 11, 25),
        "Latest Taurus horoscope",
    )

    response = client.get("/api/v1/horoscopes")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert [item["sign"] for item in data] == ["aries", "taurus"]

    aries = next(item for item in data if item["sign"] == "aries")
    assert aries["content"]["general"] == "Latest Aries horoscope"


def test_get_latest_horoscopes_returns_empty_list(client):
    response = client.get("/api/v1/horoscopes")

    assert response.status_code == 200
    assert response.json() == []


def test_get_latest_horoscope_by_sign_returns_latest_record(client, db_session):
    create_horoscope(
        db_session,
        "aries",
        date(2026, 11, 23),
        "Older Aries horoscope",
    )
    create_horoscope(
        db_session,
        "aries",
        date(2026, 11, 25),
        "Latest Aries horoscope",
    )

    response = client.get("/api/v1/horoscopes/aries")

    assert response.status_code == 200

    data = response.json()

    assert set(data) == {
        "id",
        "sign",
        "date",
        "content",
        "model",
        "prompt_version",
        "created_at",
    }

    assert data["sign"] == "aries"
    assert data["date"] == "2026-11-25"
    assert data["content"] == {
        "general": "Latest Aries horoscope",
        "love": "Love forecast",
        "work": "Work forecast",
        "wellbeing": "Wellbeing forecast",
    }
    assert data["model"] == "test-model"
    assert data["prompt_version"] == "test-v1"
    assert isinstance(data["id"], str)
    assert isinstance(data["created_at"], str)


def test_get_latest_horoscope_by_sign_returns_404_when_not_found(client):
    response = client.get("/api/v1/horoscopes/aries")

    assert response.status_code == 404
    assert response.json()["detail"] == "No horoscope found for sign 'aries'."


def test_get_latest_horoscope_by_sign_returns_422_for_invalid_sign(client):
    response = client.get("/api/v1/horoscopes/invalid")

    assert response.status_code == 422



def test_get_latest_horoscopes_returns_all_twelve_signs(client, db_session):
    signs = [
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

    for sign in signs:
        create_horoscope(
            db_session,
            sign,
            date(2026, 11, 25),
            f"{sign.title()} horoscope",
        )

    response = client.get("/api/v1/horoscopes")

    assert response.status_code == 200

    data = response.json()
    returned_signs = [item["sign"] for item in data]

    assert len(data) == 12
    assert returned_signs == sorted(signs)
    assert len(set(returned_signs)) == 12
