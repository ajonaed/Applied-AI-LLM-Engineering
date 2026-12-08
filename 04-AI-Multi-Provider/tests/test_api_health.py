from main import app


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_providers(client):
    response = client.get("/providers")

    assert response.status_code == 200
    providers = response.json()["Providers"]
    assert {provider["Name"] for provider in providers} == {
        "Retry Client",
        "Permanent Failure Client",
        "Normal Client",
        "Ollama client",
    }
    assert len(providers) == 4


def test_get_providers_when_empty(client):
    app.state.clients = []

    response = client.get("/providers")

    assert response.status_code == 200
    assert response.json() == {"Providers": []}
