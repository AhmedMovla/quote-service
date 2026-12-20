# Quote Service

A lightweight REST API developed for the Modern Software Engineering course.

## Group Information

- Group number: YOUR_GROUP_NUMBER
- Member 1: Ahmed Movla
- Member 2: TEAMMATE_FULL_NAME

## Technologies

Python, FastAPI, SQLite, Pytest, Ruff, Docker, GitHub Actions and OpenAPI.

## API Endpoints

| Method | Endpoint | Authentication |
|---|---|---|
| GET | /v1/health | Public |
| GET | /v1/quotes | Public |
| GET | /v1/quotes/daily | Public |
| POST | /v1/quotes | Admin |
| DELETE | /v1/quotes/{quote_id} | Admin |

## Installation

Create a virtual environment:

    python -m venv .venv

Activate it on Windows:

    .venv\Scripts\activate

On Linux:

    source .venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

## Configuration

| Variable | Description | Default |
|---|---|---|
| API_KEY | Administrator authentication key | Not configured |
| DB_PATH | SQLite database location | quotes.db |
| PORT | Container listening port | 8000 |

Generate an administrative key:

    python -c "import secrets; print(secrets.token_hex(32))"

Set the generated key in PowerShell:

    $env:API_KEY = "YOUR_GENERATED_KEY"

On Linux:

    export API_KEY="YOUR_GENERATED_KEY"

## Running the Service

    python -m uvicorn src.main:app --host 0.0.0.0 --port 8000

Swagger documentation:

    http://localhost:8000/docs

Use the Authorize button in Swagger to enter the configured API key before accessing administrative endpoints.

The database is initially empty. Add a quote using the POST endpoint before requesting the daily quote.

## Automated Testing

    python -m pytest tests -v --cov=src --cov-report=term-missing

Local test results:

- 13 automated tests passed.
- 94% code coverage.

## Code Quality

    ruff check src tests

## Security Scanning

    pip-audit

## Docker

Build the image:

    docker build -t quote-service .

Start the container:

    docker run --rm -p 8000:8000 -e API_KEY=YOUR_GENERATED_KEY -v quote-data:/data quote-service

The named Docker volume preserves the SQLite database.

## Continuous Integration

GitHub Actions runs linting, automated tests, coverage reporting, dependency vulnerability scanning and Docker image building on pushes and pull requests.

## Documentation

- [OpenAPI Specification](docs/openapi.json)
- [Security Notes](docs/SECURITY.md)
- [Service Level Objectives](docs/SLO.md)
- [Changelog](docs/CHANGELOG.md)

## Version

1.0.0