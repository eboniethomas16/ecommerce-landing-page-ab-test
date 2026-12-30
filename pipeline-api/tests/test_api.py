"""Automated tests for the Week 3 FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metrics() -> None:
    response = client.get("/metrics")

    assert response.status_code == 200
    data = response.json()
    assert data["experiment_id"] == "home-vs-lander-1"
    assert data["bounce_rate_reduction_pp"] == pytest.approx(5.098677049)
    assert data["ci95_lower_pp"] < data["bounce_rate_reduction_pp"]
    assert data["bounce_rate_reduction_pp"] < data["ci95_upper_pp"]


def test_experiments() -> None:
    response = client.get("/experiments")

    assert response.status_code == 200
    assert response.json() == [
        {
            "experiment_id": "home-vs-lander-1",
            "baseline": "/home",
            "variant": "/lander-1",
            "status": "completed",
        }
    ]


def test_ask_valid_request_is_not_implemented() -> None:
    response = client.post("/ask", json={"question": "Did bounce rate drop?"})

    assert response.status_code == 501


def test_ask_rejects_empty_question() -> None:
    response = client.post("/ask", json={"question": ""})

    assert response.status_code == 422


def test_ask_rejects_missing_question() -> None:
    response = client.post("/ask", json={})

    assert response.status_code == 422


def test_metrics_missing_file_returns_503(
    monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    monkeypatch.setenv("AB_TEST_METRICS_PATH", str(tmp_path / "missing.json"))

    response = client.get("/metrics")

    assert response.status_code == 503
