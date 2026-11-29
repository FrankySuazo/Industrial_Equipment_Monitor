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

#contians any machine readings stored      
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


# Query SQLite and return historical machine readings as dictionaries
def get_database_history():
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()
        cursor.execute("""
            SELECT id, machine_id, machine_name,
                   temperature, status, recorded_at
            FROM machine_readings
            ORDER BY id DESC
        """)
        #convert the results into dictionaries
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")
