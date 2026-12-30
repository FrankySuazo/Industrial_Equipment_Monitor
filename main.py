#import FastAPI and the generate_machine_readings function from the simulator module
import sqlite3
from fastapi import FastAPI, HTTPException, Query
from simulator import generate_machine_readings, get_critical_machines
from database import (
    initialize_database,
    save_readings_to_database,
    get_database_history,
    get_latest_machine_readings
)
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from fastapi.staticfiles import StaticFiles


# Create the FastAPI application
app = FastAPI()


# Locate the frontend directory
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"

# Serve the web dashboard through FastAPI
app.mount(
    "/dashboard",
    StaticFiles(directory=FRONTEND_DIR, html=True),
    name="dashboard"
)


# Allow the local HTML dashboard to access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["null"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


# Initialize the SQLite database
initialize_database()


# Restore saved readings or initialize missing machines
def initialize_machine_readings():
    saved_readings = get_latest_machine_readings()

    saved_by_id = {
        machine["id"]: machine
        for machine in saved_readings
    }

    initial_readings = []

    for machine in generate_machine_readings():
        initial_readings.append(
            saved_by_id.get(machine["id"], machine)
        )

    return initial_readings


# Initialize current machine readings
readings = initialize_machine_readings()


#function to return a welcome message when the root endpoint is accessed
@app.get("/")
def home():
    return {"message": "Industrial Equipment Monitor API"}

@app.get("/machines")
def get_machines():
    return readings


# Retrieve historical machine readings from SQLite
@app.get("/machines/history")
def get_machine_history(
    limit: int | None = Query(default=None, ge=1, le=1000)
):
    return get_database_history(limit)


#function to return the list of machines that are in a critical state
@app.get("/machines/critical")
def get_critical_machine_readings():
    return get_critical_machines(readings)



# Generate new machine readings and save them safely
@app.post("/machines/refresh")
def refresh_machine_readings():
    global readings

    # Generate new readings without changing the current data
    new_readings = generate_machine_readings()

    try:
        # Save the readings before updating application state
        save_readings_to_database(new_readings)

    except sqlite3.Error as error:
        # Return an API error without exposing database details
        raise HTTPException(
            status_code=500,
            detail="Unable to save machine readings."
        ) from error

    # Update the current readings only after saving succeeds
    readings = new_readings

    return readings


#Count the machine status
@app.get("/machines/summary")
def get_machine_summary():
    normal = 0
    warning = 0
    critical = 0

    for machine in readings:
        if machine["status"] == "NORMAL":
            normal += 1
        elif machine["status"] == "WARNING":
            warning += 1
        elif machine["status"] == "CRITICAL":
            critical += 1
    return {
        "total_machines": len(readings),
        "normal": normal,
        "warning": warning,
        "critical": critical 
    }


#function to return the details of a specific machine by its ID
@app.get("/machines/{machine_id}")
def get_machine_by_id(machine_id: int):

    for machine in readings:
        if machine["id"] == machine_id:
            return machine

    raise HTTPException(
        status_code=404,
        detail="Machine not found"
)


    
