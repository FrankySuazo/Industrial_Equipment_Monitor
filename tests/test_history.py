import pytest
import database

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