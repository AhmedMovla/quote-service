import os
import tempfile

import pytest
from fastapi.testclient import TestClient

temp_dir = tempfile.TemporaryDirectory()

os.environ["DB_PATH"] = os.path.join(temp_dir.name, "test.db")
os.environ["API_KEY"] = "test-key"

from src.main import app, get_db, requests_log  # noqa: E402

client = TestClient(app)
headers = {"X-API-Key": "test-key"}

quote = {
    "text": "Knowledge is power.",
    "author": "Francis Bacon"
}


@pytest.fixture(autouse=True)
def reset_database():
    conn = get_db()
    conn.execute("DELETE FROM quotes")
    conn.commit()
    conn.close()
    requests_log.clear()


def test_health():
    response = client.get("/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_empty_quotes():
    response = client.get("/v1/quotes")
    assert response.status_code == 200
    assert response.json() == []


def test_add_quote():
    response = client.post(
        "/v1/quotes", json=quote, headers=headers
    )
    assert response.status_code == 201
    assert response.json()["text"] == quote["text"]


def test_list_quotes():
    client.post("/v1/quotes", json=quote, headers=headers)
    response = client.get("/v1/quotes")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_daily_quote():
    client.post("/v1/quotes", json=quote, headers=headers)
    response = client.get("/v1/quotes/daily")
    assert response.status_code == 200
    assert response.json()["text"] == quote["text"]


def test_daily_quote_empty():
    response = client.get("/v1/quotes/daily")
    assert response.status_code == 404


def test_missing_api_key():
    response = client.post("/v1/quotes", json=quote)
    assert response.status_code == 401


def test_invalid_api_key():
    response = client.post(
        "/v1/quotes",
        json=quote,
        headers={"X-API-Key": "wrong"}
    )
    assert response.status_code == 401


def test_invalid_input():
    response = client.post(
        "/v1/quotes",
        json={"text": "", "author": ""},
        headers=headers
    )
    assert response.status_code == 422


def test_delete_quote():
    created = client.post(
        "/v1/quotes", json=quote, headers=headers
    )
    quote_id = created.json()["id"]

    response = client.delete(
        f"/v1/quotes/{quote_id}", headers=headers
    )
    assert response.status_code == 200
    assert client.get("/v1/quotes").json() == []


def test_delete_nonexistent_quote():
    response = client.delete(
        "/v1/quotes/99999", headers=headers
    )
    assert response.status_code == 404


def test_unauthorized_delete():
    response = client.delete("/v1/quotes/1")
    assert response.status_code == 401


def test_rate_limit():
    for _ in range(60):
        assert client.get("/v1/health").status_code == 200

    response = client.get("/v1/health")
    assert response.status_code == 429