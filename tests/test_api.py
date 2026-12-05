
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


# Verify the summary counts match the current machine readings
def test_machine_summary():
    response = client.get("/machines/summary")

    assert response.status_code == 200

    summary = response.json()

    # Verify the expected summary fields exist
    assert "total_machines" in summary
    assert "normal" in summary
    assert "warning" in summary
    assert "critical" in summary

    # The total must equal the sum of all status categories
    total_statuses = (
        summary["normal"]
        + summary["warning"]
        + summary["critical"]
    )

    assert summary["total_machines"] == total_statuses
    assert summary["total_machines"] == 3


# Verify an unknown machine ID returns HTTP 404
def test_invalid_machine_id():
    response = client.get("/machines/999")

    assert response.status_code == 404
