import pytest
import database
from main import initialize_machine_readings


# Create an isolated database for each startup test
@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_startup.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)

    database.initialize_database()

    return db_path


# Verify startup behavior when no saved readings exist
def test_startup_empty_database(test_db):
    readings = initialize_machine_readings()

    assert len(readings) == 3

    assert [machine["id"] for machine in readings] == [1, 2, 3]

    assert all(
        60 <= machine["temperature"] <= 110
        for machine in readings
    )

    assert database.get_database_history() == []


# Verify startup behavior when some machines have saved readings
def test_startup_incomplete_database(test_db):
    saved_machine = {
        "id": 1,
        "name": "Laser Welder",
        "temperature": 105,
        "status": "CRITICAL"
    }

    database.save_readings_to_database([saved_machine])

    readings = initialize_machine_readings()

    assert len(readings) == 3

    assert [machine["id"] for machine in readings] == [1, 2, 3]

    assert readings[0] == saved_machine

    assert all(
        60 <= machine["temperature"] <= 110
        for machine in readings[1:]
    )

    assert len(database.get_database_history()) == 1


    # Verify startup restores the latest saved readings
def test_startup_complete_database(test_db):
    saved_machines = [
        {
            "id": 1,
            "name": "Laser Welder",
            "temperature": 105,
            "status": "CRITICAL"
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
            "temperature": 75,
            "status": "NORMAL"
        }
    ]

    database.save_readings_to_database(saved_machines)

    # Save a newer reading for the Laser Welder
    saved_machines[0]["temperature"] = 85
    saved_machines[0]["status"] = "WARNING"

    database.save_readings_to_database([saved_machines[0]])

    readings = initialize_machine_readings()

    assert len(readings) == 3
    assert readings == saved_machines
    assert len(database.get_database_history()) == 4