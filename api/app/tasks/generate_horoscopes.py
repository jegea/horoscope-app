import argparse
import logging
import sys
from datetime import date, datetime
from time import perf_counter
from zoneinfo import ZoneInfo

from app.core.database import SessionLocal
from app.services.generation import generate_daily_horoscopes

logger = logging.getLogger(__name__)

TIMEZONE = ZoneInfo("Europe/Madrid")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate daily horoscopes for all zodiac signs."
    )
    parser.add_argument(
        "--date",
        type=date.fromisoformat,
        default=None,
        help="Horoscope date in YYYY-MM-DD format. Defaults to today.",
    )
    return parser.parse_args()



def main() -> int:
    args = parse_args()
    horoscope_date = args.date or datetime.now(TIMEZONE).date()

    print(f"Starting horoscope generation for {horoscope_date}...")

    started_at = perf_counter()
    db = SessionLocal()

    try:
        result = generate_daily_horoscopes(
            db=db,
            horoscope_date=horoscope_date,
        )

        total_generated = result.generated
        total_skipped = result.skipped
        attempts = 1

        if result.failed:
            print(
                f"\nFirst attempt failed for {result.failed} sign(s). "
                "Retrying generation..."
            )

            attempts = 2
            retry_result = generate_daily_horoscopes(
                db=db,
                horoscope_date=horoscope_date,
            )

            total_generated += retry_result.generated
            total_skipped += retry_result.skipped
            result = retry_result

        duration = perf_counter() - started_at

        print("\nGeneration completed.")
        print(f"Date:      {horoscope_date}")
        print(f"Duration:  {duration:.1f} seconds")
        print(f"Generated: {total_generated}")
        print(f"Skipped:   {total_skipped}")
        print(f"Failed:    {result.failed}")
        print(f"Attempts:  {attempts}")

        if result.errors:
            print("\nErrors:")

            for sign, error in result.errors.items():
                print(f"- {sign}: {error}")

        return 1 if result.failed else 0

    except Exception:
        logger.exception("Horoscope generation process failed.")
        print(
            "Horoscope generation process failed.",
            file=sys.stderr,
        )
        return 1

    finally:
        db.close()



if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    sys.exit(main())
