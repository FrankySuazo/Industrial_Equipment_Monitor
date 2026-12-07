
# Import the SQLite database module
import sqlite3
import database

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
    with sqlite3.connect(test_db) as connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM machine_readings"
        )

        saved_records = cursor.fetchone()[0]

    # Each refresh should save three machine readings
    assert saved_records == 3
