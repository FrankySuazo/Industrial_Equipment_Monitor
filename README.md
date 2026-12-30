# Industrial Equipment Monitor

A full-stack industrial equipment monitoring application that simulates machine temperature readings, evaluates equipment health, stores historical data, and displays operational information through an interactive web dashboard.

## Features

- Simulated monitoring of three industrial machines
- Equipment health classification: Normal, Warning, and Critical
- Interactive temperature trends and historical readings
- Equipment alerts based on temperature thresholds
- Persistent SQLite database storage
- Restoration of saved readings after application restarts
- Connection status and stale data indicators
- Responsive dark-themed dashboard
- REST API with interactive Swagger documentation
- 22 automated tests covering core application functionality

## Technology Stack

| Technology | Purpose                            |
| ---------- | ---------------------------------- |
| Python     | Application logic and simulation   |
| FastAPI    | REST API and frontend hosting      |
| SQLite     | Persistent data storage            |
| HTML5      | Dashboard structure                |
| CSS3       | Responsive dashboard styling       |
| JavaScript | Frontend logic and API integration |
| Chart.js   | Temperature visualization          |
| Pytest     | Automated testing                  |
| HTTPX2     | API testing                        |
| Uvicorn    | ASGI application server            |

## Application Architecture

```mermaid
flowchart TD
    A[Web Browser] --> B[FastAPI Server]
    B --> C[Frontend Dashboard]
    B --> D[REST API]
    D --> E[Machine Simulator]
    D --> F[Database Module]
    F --> G[(SQLite Database)]
```

## Monitored Equipment

| Machine ID | Equipment      |
| ---------- | -------------- |
| 1          | Laser Welder   |
| 2          | Conveyor       |
| 3          | Cooling System |

### Temperature Thresholds

| Status   | Temperature     |
| -------- | --------------- |
| NORMAL   | Below 80°F      |
| WARNING  | 80–99°F         |
| CRITICAL | 100°F and above |

These thresholds are illustrative simulation values, not validated industrial safety limits.

## Installation

### Prerequisites

- Python 3.14 (tested version)
- Git

### 1. Create a virtual environment

From the project directory:

```powershell
python -m venv .venv
```

### 2. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Start the application

```powershell
python -m uvicorn main:app
```

### 5. Open the application

- Dashboard: http://127.0.0.1:8000/dashboard/
- API: http://127.0.0.1:8000/
- Swagger documentation: http://127.0.0.1:8000/docs

The SQLite database is initialized automatically when the application starts.

## API Endpoints

| Method | Endpoint               | Description                    |
| ------ | ---------------------- | ------------------------------ |
| GET    | /                      | API welcome message            |
| GET    | /machines              | Current machine readings       |
| GET    | /machines/history      | Historical readings            |
| GET    | /machines/critical     | Critical equipment             |
| GET    | /machines/summary      | Equipment health summary       |
| GET    | /machines/{machine_id} | Individual machine details     |
| POST   | /machines/refresh      | Generate and save new readings |

The history endpoint supports an optional limit parameter between 1 and 1000.

Example:

```text
/machines/history?limit=60
```

## Project Structure

```text
industrial-equipment-monitor/
├── main.py
├── simulator.py
├── database.py
├── storage.py
├── machine_monitor.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── tests/
│   ├── test_api.py
│   ├── test_database.py
│   ├── test_history.py
│   ├── test_simulator.py
│   └── test_startup.py
├── requirements.txt
├── .gitignore
└── README.md
```

The SQLite database is generated locally and excluded from version control.

The original CSV storage and terminal application are retained as legacy implementations documenting the project's development.

## Automated Testing

Run the complete test suite:

```powershell
python -m pytest -v -W always::ResourceWarning
```

Version 1.0 validation results:

- 22 automated tests passed
- Zero test warnings
- No broken package requirements

## Engineering Highlights

- Centralized API requests reduced redundant network calls.
- Parameterized SQL queries support efficient historical data retrieval.
- SQLite transactions preserve data integrity.
- Database connections are explicitly closed.
- Application state is updated only after successful database writes.
- Saved machine readings are restored during application startup.
- Failed dashboard updates are identified through data status indicators.
- Frontend and backend are served through a single FastAPI application.

## Dashboard Preview

![Industrial Equipment Monitor Dashboard](docs/dashboard.png)

## Project Purpose

This project was developed to combine industrial automation concepts with full-stack software engineering while practicing Python, REST API development, relational databases, frontend development, automated testing, and version control.

## Limitations

- Equipment readings are simulated rather than collected from physical sensors.
- Readings are refreshed manually rather than continuously streamed.
- The application is designed for single-worker operation.
- Chart.js requires access to its external CDN.
- Authentication and industrial safety controls are outside the project scope.

This application is a portfolio demonstration and is not intended to control physical industrial equipment.

## Release

Version 1.0.0 — December 2026

## Author

Dilennys (Franky) Suazo

Automation Engineer | Software Engineering Student
