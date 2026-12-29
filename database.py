#Import with Python's built-in library for working with SQLite databases
import sqlite3
from pathlib import Path
import csv
from contextlib import contextmanager, closing


#The database location:
DB_PATH = Path(__file__).resolve().parent / "machine_monitor.db"

# Manage database connections and transactions
@contextmanager
def get_database_connection():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:
            yield connection


def initialize_database():
    with get_database_connection() as connection:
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
    with get_database_connection() as connection:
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
def get_database_history(limit=None):
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        query = """
            SELECT id, machine_id, machine_name,
                   temperature, status, recorded_at
            FROM machine_readings
            ORDER BY id DESC
        """

        # Apply an optional record limit
        if limit is not None:
            query += " LIMIT ?"
            cursor.execute(query, (limit,))
        else:
            cursor.execute(query)

        # Convert the results into dictionaries
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


# Retrieve the latest saved reading for each machine
def get_latest_machine_readings():
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        cursor.execute("""
            SELECT machine_id AS id,
                   machine_name AS name,
                   temperature,
                   status
            FROM machine_readings
            WHERE id IN (
                SELECT MAX(id)
                FROM machine_readings
                GROUP BY machine_id
            )
            ORDER BY machine_id ASC
        """)

        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    
def inspect_csv_history():
    csv_path = Path(__file__).parent / "machine_readings.csv"

    if not csv_path.exists():
        print("No csv history file found.")
        return
    with open(csv_path,"r", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    print(f"CSV records found: {len(rows)}")
    print(f"CSV columns: {reader.fieldnames}")

    if rows:
        print(f"First record: {rows[0]}")


# Import historical CSV readings into SQLite only once
def migrate_csv_to_database():
    csv_path = Path(__file__).resolve().parent / "machine_readings.csv"

    if not csv_path.exists():
        print("No CSV file found.")
        return

    with open(csv_path, "r", newline="") as file:
        rows = list(csv.DictReader(file))

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        # Track completed migrations
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS migrations (
                name TEXT PRIMARY KEY
            )
        """)

        migration_name = "initial_csv_history"

        cursor.execute(
            "SELECT name FROM migrations WHERE name = ?",
            (migration_name,)
        )

        if cursor.fetchone():
            print("CSV history has already been migrated.")
            return

        # Insert historical readings without inventing timestamps
        for row in rows:
            cursor.execute("""
                INSERT INTO machine_readings
                (machine_id, machine_name, temperature, status, recorded_at)
                VALUES (?, ?, ?, ?, NULL)
            """, (
                int(row["Machine ID"]),
                row["Machine Name"],
                int(row["Temperature"]),
                row["Status"]
            ))

        # Mark the migration complete in the same transaction
        cursor.execute(
            "INSERT INTO migrations (name) VALUES (?)",
            (migration_name,)
        )

    print(f"Successfully migrated {len(rows)} CSV records.")


# Display the total number of stored readings and migrated CSV records
def verify_database_migration():
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM machine_readings")
        total_records = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM machine_readings
            WHERE recorded_at IS NULL
        """)
        migrated_records = cursor.fetchone()[0]

        print(f"Total database records: {total_records}")
        print(f"Historical CSV records: {migrated_records}")


if __name__ == "__main__":
    # Initialize the SQLite database when this file runs directly
    initialize_database()
    print("Database initialized successfully.")
    

