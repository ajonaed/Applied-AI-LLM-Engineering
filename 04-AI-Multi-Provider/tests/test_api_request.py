from main import app
import pytest

'''Whenever you struggle to write a test case, ask yourself three questions:
1. What do I need to prepare?
2. What operation am I testing?
3. What should happen if the operation works correctly?
This pattern will help you throughout your software engineering career.'''

def test_empty_request_history(client):
    response = client.get("/requests")

    assert response.status_code == 200
    assert response.json() == []
    
    
# def test_invalid_request_limit(client):
#     response = client.get("/requests?limit=0")

#     assert response.status_code == 422
    
    
''' But what if we also want to test -1, 51, and "abc"?

You could write four separate functions. However, pytest provides a better mechanism.
Parameterized testing
'''

@pytest.mark.parametrize("limit", [0, -1, 51, "abc"])
def test_invalid_request_limit(client, limit):
    response = client.get(
        "/requests",
        params={"limit": limit}
    )

    assert response.status_code == 422
    # assert "jonaed" in response.json() <-- this is to show how multiple assertions 
    # can be made in a single test function. You can assert on the response body,
    # headers, etc.