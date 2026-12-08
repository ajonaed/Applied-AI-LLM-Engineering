from main import app
from src.clients.mock_client import MockClient

'''Whenever you struggle to write a test case, ask yourself three questions:
1. What do I need to prepare?
2. What operation am I testing?
3. What should happen if the operation works correctly?
This pattern will help you throughout your software engineering career.'''

def test_create_inference(client):
    # Arrange
    app.state.clients = [
        MockClient(name="Test Provider", delay=0.01)
    ]

    payload = {"prompt": "Explain artificial intelligence"}

    # Act
    response = client.post("/inference", json=payload)

    # Assert
    assert response.status_code == 200

    data = response.json()

    assert data["request_id"] == 1
    assert data["prompt"] == payload["prompt"]
    assert len(data["responses"]) == 1
    assert data["responses"][0]["success"] is True
    
    
# def test_failed_inference(client):
#     # Arrange
#     app.state.clients = [
#         MockClient(name="Test Provider", delay=0.01)
#     ]

#     payload = {"prompt": "Ex"}

#     # Act
#     response = client.post("/inference", json=payload)

#     # Assert
#     assert response.status_code == 422
def test_provider_failure(client):
    # Arrange
    app.state.clients = [
        MockClient(name="Success Provider", delay=0.01),
        MockClient(
            name="Failed Provider",
            delay=0.01,
            should_fail=True
        )
    ]

    payload = {"prompt": "Explain artificial intelligence"}

    # Act
    response = client.post("/inference", json=payload)

    # Assert
    assert response.status_code == 200

    data = response.json()
    assert len(data["responses"]) == 2

    results = {
        result["provider"]: result
        for result in data["responses"]
    }

    successful = results["Success Provider"]
    failed = results["Failed Provider"]

    assert successful["success"] is True
    assert successful["response"] is not None
    assert successful["error"] is None

    assert failed["success"] is False
    assert failed["response"] is None
    assert failed["error"] is not None