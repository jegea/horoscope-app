from datetime import date

from app.schemas.horoscope import ZodiacSign

PROMPT_VERSION = "horoscope-v1"

SUPPORTED_LANGUAGES = {
    "en": "English",
    "es": "Spanish",
}

SIGN_NAMES = {
    "aries": "Aries",
    "taurus": "Taurus",
    "gemini": "Gemini",
    "cancer": "Cancer",
    "leo": "Leo",
    "virgo": "Virgo",
    "libra": "Libra",
    "scorpio": "Scorpio",
    "sagittarius": "Sagittarius",
    "capricorn": "Capricorn",
    "aquarius": "Aquarius",
    "pisces": "Pisces",
}


def build_horoscope_prompt(
    sign: ZodiacSign,
    horoscope_date: date,
    language: str = "en",
) -> str:
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    sign_name = SIGN_NAMES[sign]
    language_name = SUPPORTED_LANGUAGES[language]

    return f"""
You are an experienced astrology writer specializing in daily horoscopes.

Generate a daily horoscope for the zodiac sign {sign_name}
for the date {horoscope_date.isoformat()}.

LANGUAGE AND TONE
- Write the entire horoscope in {language_name}.
- Use natural, fluent and engaging language.
- Maintain a warm, elegant, positive and reflective tone.
- Avoid absolute predictions, fatalism and alarmist statements.
- Avoid clichés and overly generic advice.
- Present astrology as entertainment and personal reflection,
  not as scientific fact.

CONTENT
Generate four independent sections:

1. general: Overall outlook and main themes of the day.
2. love: Relationships, romance and emotional connections.
3. work: Career, professional projects and decisions.
4. wellbeing: Personal wellbeing, balance and self-care.

Each section must contain between 40 and 60 words.
Avoid repeating the same ideas across sections.

OUTPUT FORMAT
Return exclusively one valid JSON object.
Do not include explanations, introductions or Markdown code blocks.

The JSON structure must be exactly:

{{
    "general": "General horoscope text",
    "love": "Love and relationships text",
    "work": "Work and career text",
    "wellbeing": "Wellbeing text"
}}
""".strip()
