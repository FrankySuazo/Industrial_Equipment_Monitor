# Import the SQLite database module
import sqlite3
import database
from contextlib import closing

# Import FastAPI's testing client
from fastapi.testclient import TestClient
from main import app

# Verify that refreshing machines saves readings to a temporary database
def test_refresh_saves_to_database(tmp_path, monkeypatch):

    # Create a temporary database path for this test
    test_db = tmp_path / "test_machine_monitor.db"

    # Redirect database operations to the temporary file
    monkeypatch.setattr(database, "DB_PATH", test_db)

    # Create the database table
    database.initialize_database()

    # Send a refresh request to FastAPI
    with TestClient(app) as client:
        response = client.post("/machines/refresh")

    # Verify the API request succeeded
    assert response.status_code == 200

    # Read the records saved to the temporary database
    with closing(sqlite3.connect(test_db)) as connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM machine_readings"
        )

        saved_records = cursor.fetchone()[0]

    # Each refresh should save three machine readings
    assert saved_records == 3


# Verify that SQLite stores the same readings returned by the API
def test_saved_readings_match_api(tmp_path, monkeypatch):

    # Create an isolated database for this test
    test_db = tmp_path / "test_readings.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)

    # Initialize the database tables
    database.initialize_database()

    # Generate and save new readings through FastAPI
    with TestClient(app) as client:
        response = client.post("/machines/refresh")

    assert response.status_code == 200

    # Get the readings returned by the API
    api_readings = response.json()

    # Retrieve the saved readings from SQLite
    with closing(sqlite3.connect(test_db)) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT machine_id, machine_name, temperature, status
            FROM machine_readings
            ORDER BY machine_id
        """)

        saved_readings = cursor.fetchall()

    # Compare each API reading against its saved database record
    api_readings.sort(key=lambda machine: machine["id"])

    assert len(saved_readings) == len(api_readings)

    for saved, machine in zip(saved_readings, api_readings):
        assert saved[0] == machine["id"]
        assert saved[1] == machine["name"]
        assert saved[2] == machine["temperature"]
        assert saved[3] == machine["status"]


# Verify that a database failure does not change current readings
def test_refresh_database_failure(monkeypatch):
    import main

    # Save the readings currently held in memory
    original_readings = main.readings

    # Simulate a database failure
    def fake_database_failure(machines):
        raise sqlite3.OperationalError("Simulated database failure")

    # Replace the database-saving function temporarily
    monkeypatch.setattr(
        main,
        "save_readings_to_database",
        fake_database_failure
    )

    # Attempt to refresh the machines
    with TestClient(app) as client:
        response = client.post("/machines/refresh")

    # Verify the API reports a server error
    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Unable to save machine readings."
    )

    # Verify the previous readings were preserved
    assert main.readings == original_readings
