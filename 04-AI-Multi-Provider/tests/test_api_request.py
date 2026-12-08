import pytest

from main import app
from src.clients.mock_client import MockClient


def test_empty_request_history(client):
    response = client.get("/requests")

    assert response.status_code == 200
    assert response.json() == []


def test_list_request_history_and_limit(client):
    app.state.clients = [MockClient(name="Test Provider", delay=0.01)]
    records = []
    for prompt in ["Explain Python", "Explain FastAPI", "Explain AI"]:
        response = client.post("/inference", json={"prompt": prompt})
        assert response.status_code == 200
        records.append(response.json())

    response = client.get("/requests")
    assert response.status_code == 200
    history = response.json()
    assert len(history) == 3
    assert all(record in history for record in records)

    limited_response = client.get("/requests", params={"limit": 2})
    assert limited_response.status_code == 200
    limited_history = limited_response.json()
    assert len(limited_history) == 2
    assert all(record in records for record in limited_history)
    assert len({record["request_id"] for record in limited_history}) == 2


@pytest.mark.parametrize("limit", [0, -1, 51, "abc"])
def test_invalid_request_limit(client, limit):
    response = client.get("/requests", params={"limit": limit})

    assert response.status_code == 422


def test_get_existing_request(client):
    app.state.clients = [MockClient(name="Test Provider", delay=0.01)]
    inference_response = client.post(
        "/inference", json={"prompt": "Explain machine learning"}
    )
    assert inference_response.status_code == 200
    expected_record = inference_response.json()
    request_id = expected_record["request_id"]

    response = client.get(f"/requests/{request_id}")

    assert response.status_code == 200
    assert response.json() == expected_record


def test_missing_request(client):
    response = client.get("/requests/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Request not found"}


@pytest.mark.parametrize("request_id", [0, -1, "abc"])
def test_invalid_request_id(client, request_id):
    response = client.get(f"/requests/{request_id}")

    assert response.status_code == 422
