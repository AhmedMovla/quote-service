import json
import logging
import os
import secrets
import sqlite3
import time
from collections import defaultdict, deque
from contextlib import closing
from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


app = FastAPI(
    title="Quote Service",
    version="1.0.0",
    description="A REST API for managing and retrieving daily quotes.",
    responses={
        422: {"model": ErrorResponse, "description": "Invalid input"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)

DB_PATH = os.getenv("DB_PATH", "quotes.db")
API_KEY = os.getenv("API_KEY")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("quote-service")

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
requests_log = defaultdict(deque)


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=5)
    conn.row_factory = sqlite3.Row
    return conn


with closing(get_db()) as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            author TEXT NOT NULL
        )
    """)
    conn.commit()


class Quote(BaseModel):
    text: str = Field(min_length=1, max_length=500)
    author: str = Field(min_length=1, max_length=100)


def require_admin(key: str = Depends(api_key_header)):
    if not API_KEY or not key or not secrets.compare_digest(key, API_KEY):
        raise HTTPException(401, "Invalid or missing API key")


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"message": exc.detail}}
    )


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": {"message": "Invalid input"}}
    )


@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    start = time.monotonic()
    client = request.client.host if request.client else "unknown"

    history = requests_log[client]

    while history and start - history[0] >= 60:
        history.popleft()

    if len(history) >= 60:
        response = JSONResponse(
            status_code=429,
            content={"error": {"message": "Rate limit exceeded"}}
        )
    else:
        history.append(start)

        try:
            response = await call_next(request)
        except Exception:
            logger.exception("Unexpected server error")
            response = JSONResponse(
                status_code=500,
                content={"error": {"message": "Internal server error"}}
            )

    logger.info(json.dumps({
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "duration_ms": round((time.monotonic() - start) * 1000, 2)
    }))

    return response


@app.get("/v1/health", responses={503: {"model": ErrorResponse}})
def health():
    try:
        with closing(get_db()) as conn:
            conn.execute("SELECT 1")
        return {"status": "healthy"}
    except sqlite3.Error as err:
        raise HTTPException(503, "Database unavailable") from err

@app.get("/v1/quotes")
def get_quotes():
    with closing(get_db()) as conn:
        rows = conn.execute(
            "SELECT * FROM quotes ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]


@app.get("/v1/quotes/daily", responses={404: {"model": ErrorResponse}})
def daily_quote():
    quotes = get_quotes()

    if not quotes:
        raise HTTPException(404, "No quotes available")

    index = date.today().toordinal() % len(quotes)
    return quotes[index]

@app.post(
    "/v1/quotes",
    status_code=201,
    responses={401: {"model": ErrorResponse}},
)
def add_quote(quote: Quote, admin=Depends(require_admin)):
    with closing(get_db()) as conn:
        cursor = conn.execute(
            "INSERT INTO quotes (text, author) VALUES (?, ?)",
            (quote.text, quote.author)
        )
        conn.commit()

        return {"id": cursor.lastrowid, **quote.model_dump()}


@app.delete(
    "/v1/quotes/{quote_id}",
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def delete_quote(quote_id: int, admin=Depends(require_admin)):
    with closing(get_db()) as conn:
        cursor = conn.execute(
            "DELETE FROM quotes WHERE id = ?", (quote_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(404, "Quote not found")

        conn.commit()

    return {"message": "Quote deleted"}