#Import with Python's built-in library for working with SQLite databases
import sqlite3
from pathlib import Path


#The database location:
DB_PATH = Path(__file__).resolve().parent / "machine_monitor.db"

def initialize_database():
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS machine_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id INTEGER NOT NULL,
                machine_name TEXT NOT NULL,
                temperature INTEGER NOT NULL,
                status TEXT NOT NULL,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

#contians any machine readings        
def save_readings_to_database(machines):
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()
        for machine in machines:
            cursor.execute("""
                INSERT INTO machine_readings
                (machine_id, machine_name, temperature, status)
                VALUES (?, ?, ?, ?)
            """, (
                machine["id"],
                machine["name"],
                machine["temperature"],
                machine["status"]
            ))


if __name__ == "__main__":
    initialize_database()

    test_machines = [
        {
            "id": 1,
            "name": "Laser Welder",
            "temperature": 95,
            "status": "WARNING"
        }
    ]

    save_readings_to_database(test_machines)
    print("Test reading saved successfully.")

