from main import app
from src.clients.mock_client import MockClient


def test_create_inference(client):
    app.state.clients = [MockClient(name="Test Provider", delay=0.01)]
    payload = {"prompt": "Explain artificial intelligence"}

    response = client.post("/inference", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["request_id"] == 1
    assert data["prompt"] == payload["prompt"]
    assert len(data["responses"]) == 1
    result = data["responses"][0]
    assert result["provider"] == "Test Provider"
    assert result["success"] is True
    assert result["response"] is not None
    assert result["latency_seconds"] >= 0
    assert result["error"] is None


def test_invalid_prompt(client):
    mock = MockClient(name="Test Provider", delay=0.01)
    app.state.clients = [mock]

    response = client.post("/inference", json={"prompt": "Hi"})

    assert response.status_code == 422
    assert mock.attempt_count == 0
    assert app.state.request_history == {}


def test_provider_failure(client):
    app.state.clients = [
        MockClient(name="Success Provider", delay=0.01),
        MockClient(name="Failed Provider", delay=0.01, should_fail=True),
    ]

    response = client.post(
        "/inference", json={"prompt": "Explain artificial intelligence"}
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data["responses"]) == 2
    results = {result["provider"]: result for result in data["responses"]}
    successful = results["Success Provider"]
    failed = results["Failed Provider"]

    assert successful["success"] is True
    assert successful["response"] is not None
    assert successful["error"] is None
    assert failed["success"] is False
    assert failed["response"] is None
    assert failed["error"] is not None


def test_unique_request_ids(client):
    app.state.clients = [MockClient(name="Test Provider", delay=0.01)]
    request_ids = []

    for prompt in ["Explain Python", "Explain FastAPI", "Explain AI"]:
        response = client.post("/inference", json={"prompt": prompt})
        assert response.status_code == 200
        request_ids.append(response.json()["request_id"])

    assert len(set(request_ids)) == 3
