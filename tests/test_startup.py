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