import sqlite3
import pytest
import database
from contextlib import closing
from fastapi.testclient import TestClient
from main import app


# Create an isolated database for each test
@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_history.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)

    database.initialize_database()

    return db_path

# Verify that an empty database returns no records
def test_empty_history(test_db):
    history = database.get_database_history(60)

    assert history == []


# Verify behavior when fewer records exist than requested
def test_history_smaller_than_limit(test_db):
    machines = [
        {
            "id": 1,
            "name": "Laser Welder",
            "temperature": 75,
            "status": "NORMAL"
        },
        {
            "id": 2,
            "name": "Conveyor",
            "temperature": 90,
            "status": "WARNING"
        },
        {
            "id": 3,
            "name": "Cooling System",
            "temperature": 105,
            "status": "CRITICAL"
        }
    ]

    database.save_readings_to_database(machines)

    history = database.get_database_history(60)

    assert len(history) == 3


    # Verify that the query respects the requested record limit
def test_history_respects_limit(test_db):
    machines = [
        {
            "id": 1,
            "name": "Laser Welder",
            "temperature": 75,
            "status": "NORMAL"
        }
    ]

    # Insert 100 historical records
    for _ in range(100):
        database.save_readings_to_database(machines)

    history = database.get_database_history(60)

    assert len(history) == 60
    assert len(database.get_database_history()) == 100


    # Verify that the latest records are returned first
def test_history_descending_order(test_db):
    for temperature in range(70, 75):
        machines = [
            {
                "id": 1,
                "name": "Laser Welder",
                "temperature": temperature,
                "status": "NORMAL"
            }
        ]

        database.save_readings_to_database(machines)

    history = database.get_database_history(3)

    assert len(history) == 3

    assert [record["id"] for record in history] == [5, 4, 3]

    assert [record["temperature"] for record in history] == [74, 73, 72]


# Verify that invalid history limits are rejected
@pytest.mark.parametrize("limit", [0, -1, 1001, "abc"])
def test_invalid_history_limit(test_db, limit):
    with TestClient(app) as client:
        response = client.get(
            "/machines/history",
            params={"limit": limit}
        )

    assert response.status_code == 422

# Verify that historical records preserve missing timestamps
def test_history_mixed_timestamps(test_db):
    # Insert a historical record without a timestamp
    with closing(sqlite3.connect(test_db)) as connection:
        with connection:
            connection.execute("""
                INSERT INTO machine_readings
                (machine_id, machine_name, temperature, status, recorded_at)
                VALUES (?, ?, ?, ?, NULL)
            """, (1, "Laser Welder", 75, "NORMAL"))
    # Insert a new reading with an automatic timestamp
    machines = [
        {
            "id": 2,
            "name": "Conveyor",
            "temperature": 90,
            "status": "WARNING"
        }
    ]

    database.save_readings_to_database(machines)

    history = database.get_database_history(60)

    assert len(history) == 2
    assert history[0]["recorded_at"] is not None
    assert history[1]["recorded_at"] is None
