
# Import FastAPI's testing client
from fastapi.testclient import TestClient

# Import our existing FastAPI application
from main import app

# Create a client to send requests to the API
client = TestClient(app)


# Verify that the root endpoint returns the welcome message
def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()


# Verify that the machines endpoint returns a list
def test_get_machines():
    response = client.get("/machines")

    assert response.status_code == 200

    machines = response.json()

    assert isinstance(machines, list)
    assert len(machines) == 3
