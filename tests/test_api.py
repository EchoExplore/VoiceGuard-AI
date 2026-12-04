from fastapi.testclient import TestClient

from src.voiceguard.api import app, database


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_audit_endpoint_returns_privacy_violation():
    response = client.post("/audit", json={"transcript": "Their balance is 50000"})

    assert response.status_code == 200
    body = response.json()
    assert body["safe"] is False
    assert body["violations"][0]["rule"] == "privacy"


def test_batch_audit_endpoint():
    response = client.post(
        "/audit/batch",
        json={"transcripts": ["Hello", "This return is guaranteed"]},
    )

    assert response.status_code == 200
    assert response.json()["count"] == 2


def test_empty_transcript_is_rejected():
    response = client.post("/audit", json={"transcript": ""})

    assert response.status_code == 422


def test_summary_endpoint():
    response = client.get("/summary")

    assert response.status_code == 200
    assert "total_calls" in response.json()
