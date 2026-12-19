"""Unit tests for POST /ask. ask() itself is fake here: only the HTTP part is real."""

from contextlib import nullcontext

from fastapi.testclient import TestClient

from ai_engineering_lab.api import app
from ai_engineering_lab.ask import FIXED_MESSAGES
from ai_engineering_lab.ask_models import AskResult


def make_refusal(reason):
    return AskResult(
        answer=FIXED_MESSAGES[reason], answerable=False, reason=reason, citations=[]
    )


def make_api_client(monkeypatch, fake_ask):
    # TestClient(app) without "with" doesn't run lifespan, so no real clients are created.
    # The endpoint still reads these four values, so we set them to None.
    for name in ["genai_client", "openai_client", "model", "db_url"]:
        monkeypatch.setattr(app.state, name, None, raising=False)

    # nullcontext() is an empty context manager: "with" works, but nothing is opened
    monkeypatch.setattr(
        "ai_engineering_lab.api.psycopg.connect", lambda db_url: nullcontext()
    )
    monkeypatch.setattr("ai_engineering_lab.api.ask", fake_ask)
    return TestClient(app)


def test_question_too_long_returns_422(monkeypatch):
    # Arrange: a fake ask() that writes down every call
    calls = []

    def fake_ask(**kwargs):
        calls.append(kwargs)
        return make_refusal("off_topic")

    api_client = make_api_client(monkeypatch, fake_ask)

    # Act: 1001 characters, the limit is 1000
    response = api_client.post("/ask", json={"question": "x" * 1001, "ticker": "AAPL"})

    # Assert: rejected before ask() runs, so it costs nothing
    assert response.status_code == 422
    assert calls == []


def test_llm_unavailable_returns_503(monkeypatch):
    # Arrange
    api_client = make_api_client(
        monkeypatch, lambda **kwargs: make_refusal("llm_unavailable")
    )

    # Act
    response = api_client.post(
        "/ask", json={"question": "What were the net sales?", "ticker": "AAPL"}
    )

    # Assert: error status, but the body is still a normal AskResult
    assert response.status_code == 503
    assert response.json()["reason"] == "llm_unavailable"
    assert response.json()["answer"] == FIXED_MESSAGES["llm_unavailable"]


def test_correct_refusal_returns_200(monkeypatch):
    # Arrange
    api_client = make_api_client(
        monkeypatch, lambda **kwargs: make_refusal("insufficient_context")
    )

    # Act
    response = api_client.post(
        "/ask", json={"question": "What will net sales be in 2027?", "ticker": "AAPL"}
    )

    # Assert: "not in the filings" is a correct answer, not a server error
    assert response.status_code == 200
    assert response.json()["reason"] == "insufficient_context"
