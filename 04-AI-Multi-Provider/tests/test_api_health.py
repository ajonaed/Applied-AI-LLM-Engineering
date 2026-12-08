
from main import app
'''Whenever you struggle to write a test case, ask yourself three questions:
1. What do I need to prepare?
2. What operation am I testing?
3. What should happen if the operation works correctly?
This pattern will help you throughout your software engineering career.'''

def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}