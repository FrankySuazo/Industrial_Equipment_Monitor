#Import with Python's built-in library for working with SQLite databases
import sqlite3 
from pathlib import Path

#The database location:
DB_PATH = Path(__file__).resolve().parent / "machine_monitor.db"

