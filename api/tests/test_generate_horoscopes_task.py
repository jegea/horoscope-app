
from datetime import date
from unittest.mock import Mock

from app.services.generation import GenerationResult
from app.tasks import generate_horoscopes

HOROSCOPE_DATE = date(2026, 12, 3)


def setup_task(monkeypatch, results):
    db = Mock()

    monkeypatch.setattr(
        generate_horoscopes,
        "SessionLocal",
        lambda: db,
    )
    monkeypatch.setattr(
        generate_horoscopes,
        "generate_daily_horoscopes",
        Mock(side_effect=results),
    )
    monkeypatch.setattr(
        "sys.argv",
        [
            "generate_horoscopes",
            "--date",
            HOROSCOPE_DATE.isoformat(),
        ],
    )

    return db


def test_main_does_not_retry_when_generation_succeeds(
    monkeypatch,
    capsys,
):
    db = setup_task(
        monkeypatch,
        [
            GenerationResult(generated=12),
        ],
    )

    exit_code = generate_horoscopes.main()

    output = capsys.readouterr().out

    assert exit_code == 0
    assert "Generated: 12" in output
    assert "Skipped:   0" in output
    assert "Failed:    0" in output
    assert "Attempts:  1" in output

    generate_horoscopes.generate_daily_horoscopes.assert_called_once_with(
        db=db,
        horoscope_date=HOROSCOPE_DATE,
    )
    db.close.assert_called_once()


def test_main_retries_and_accumulates_results(
    monkeypatch,
    capsys,
):
    db = setup_task(
        monkeypatch,
        [
            GenerationResult(
                generated=10,
                failed=2,
                errors={"gemini": "Temporary provider error"},
            ),
            GenerationResult(
                generated=2,
                skipped=10,
            ),
        ],
    )

    exit_code = generate_horoscopes.main()

    output = capsys.readouterr().out

    assert exit_code == 0
    assert "Generated: 12" in output
    assert "Skipped:   10" in output
    assert "Failed:    0" in output
    assert "Attempts:  2" in output
    assert "Temporary provider error" not in output

    assert (
        generate_horoscopes.generate_daily_horoscopes.call_count
        == 2
    )
    db.close.assert_called_once()


def test_main_returns_error_when_retry_also_fails(
    monkeypatch,
    capsys,
):
    db = setup_task(
        monkeypatch,
        [
            GenerationResult(
                generated=10,
                failed=2,
                errors={"gemini": "Temporary provider error"},
            ),
            GenerationResult(
                skipped=10,
                failed=2,
                errors={"gemini": "Provider unavailable"},
            ),
        ],
    )

    exit_code = generate_horoscopes.main()

    output = capsys.readouterr().out

    assert exit_code == 1
    assert "Generated: 10" in output
    assert "Skipped:   10" in output
    assert "Failed:    2" in output
    assert "Attempts:  2" in output
    assert "gemini: Provider unavailable" in output

    assert (
        generate_horoscopes.generate_daily_horoscopes.call_count
        == 2
    )
    db.close.assert_called_once()
