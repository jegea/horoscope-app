# Horoscope App

An AI-powered daily horoscope application that generates personalized readings for all twelve zodiac signs.

The application uses a React frontend, a Python FastAPI backend, PostgreSQL for persistence, and OpenRouter to generate horoscope content using large language models.

![Horoscope app screenshot](assets/screenshot-01.png)

## Tech Stack

**Frontend**
- React
- TypeScript
- Vite

**Backend**
- Python 3.13
- FastAPI
- SQLAlchemy
- Alembic
- Pydantic

**Infrastructure**
- PostgreSQL 17
- Docker Compose

**AI Integration**
- OpenRouter API
- Configurable LLM provider and model

## Project Structure

```text
horoscope-app/
├── api/
│   ├── app/
│   │   ├── core/
│   │   ├── llm/
│   │   ├── models/
│   │   ├── prompts/
│   │   ├── repositories/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── tasks/
│   ├── migrations/
│   ├── tests/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements-dev.txt
├── web/
│   ├── src/
│   ├── Dockerfile
│   └── package.json
├── compose.yml
└── .env.example
```

## Getting Started

### Prerequisites

- Docker
- Docker Compose
- An OpenRouter API key

### Configuration

Create a `.env` file in the project root using the example configuration:

```bash
cp .env.example .env
```

Configure the required environment variables:

| Variable | Description |
|---|---|
| `POSTGRES_DB` | PostgreSQL database name |
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `DATABASE_URL` | Database connection string |
| `API_PORT` | Backend host port (default: 8011) |
| `WEB_PORT` | Frontend host port (default: 5176) |
| `POSTGRES_PORT` | PostgreSQL host port (default: 5441) |
| `LLM_PROVIDER` | LLM provider (default: `openrouter`) |
| `LLM_MODEL` | Model identifier supported by the provider |
| `OPENROUTER_API_KEY` | OpenRouter API key |

Make sure `DATABASE_URL` uses the same credentials configured for PostgreSQL.

### Start the application

Build and start all services:

```bash
docker compose up -d --build
```

The application will be available at:

- Frontend: http://localhost:5176
- Backend API: http://localhost:8011
- API documentation (Swagger): http://localhost:8011/docs

## Database Migrations

Apply all pending migrations:

```bash
docker compose exec api alembic upgrade head
```

Check the current migration version:

```bash
docker compose exec api alembic current
```

## Running Tests

The backend test suite uses a separate PostgreSQL database named `horoscope_test`.

Create it once if it does not already exist:

```bash
docker compose exec db sh -c 'createdb -U "$POSTGRES_USER" horoscope_test'
```

Run the backend tests:

```bash
docker compose exec api pytest
```

Run tests with coverage:

```bash
docker compose exec api pytest --cov=app
```

## Code Quality

Run Ruff to check the backend code:

```bash
docker compose exec api ruff check .
```

## Horoscope Generation

Horoscopes can be generated manually through the backend CLI.

Generate horoscopes for the current date:

```bash
docker compose exec api python -m app.tasks.generate_horoscopes
```

Generate horoscopes for a specific date:

```bash
docker compose exec api python -m app.tasks.generate_horoscopes --date 1970-01-01
```

The generation process:

- Generates readings for all twelve zodiac signs.
- Skips horoscopes that already exist for the requested date.
- Retries the generation process once if some readings fail.
- Reports generated, skipped and failed horoscopes.
- Returns a non-zero exit code if generation still fails after the retry.

Each horoscope is persisted independently, allowing incomplete generations to be safely retried without overwriting existing readings.

## License

Not specified yet.