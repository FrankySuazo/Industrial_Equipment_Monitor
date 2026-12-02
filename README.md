# Industrial Equipment Monitor

A Python-based industrial equipment monitoring application designed to simulate machine operations, track equipment status, and demonstrate backend software engineering concepts.

## Project Goals

- Practice Python programming and backend software development.
- Simulate industrial equipment and machine operating states.
- Monitor machine temperatures and equipment conditions.
- Build a REST API for retrieving and updating equipment information.
- Implement persistent data storage and historical monitoring.
- Eventually develop a web dashboard for equipment visualization.

## Technology Stack

**Currently implemented:**

- **Language:** Python
- **Backend:** FastAPI
- **API Server:** Uvicorn
- **Database:** SQLite
- **Data Storage:** SQLite (primary), CSV (legacy backup)
- **Version Control:** Git and GitHub

**Planned:**

- **Frontend:** HTML, CSS, JavaScript
- **Visualization:** Web-based monitoring dashboard

## Features

- Simulated temperature readings for industrial machines.
- Automatic classification of equipment conditions:
  - NORMAL: Below 80
  - WARNING: 80–99
  - CRITICAL: 100 or above
- REST API for retrieving machine information.
- Machine-specific lookup using an ID.
- Critical machine filtering.
- Machine reading refresh functionality.
- CSV-based historical data storage.
- Summary endpoint showing machine status counts.

_Temperature thresholds are simulated for demonstration purposes._

## API Endpoints

| Method | Endpoint                 | Description                                  |
| ------ | ------------------------ | -------------------------------------------- |
| GET    | `/`                      | Application welcome message                  |
| GET    | `/machines`              | Retrieve current machine readings            |
| GET    | `/machines/history`      | Retrieve historical CSV readings             |
| GET    | `/machines/critical`     | Retrieve machines with critical temperatures |
| GET    | `/machines/summary`      | Retrieve machine status counts               |
| GET    | `/machines/{machine_id}` | Retrieve a specific machine                  |
| POST   | `/machines/refresh`      | Generate and save updated machine readings   |

## Installation and Usage

1. Clone the repository and navigate to the project directory.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the FastAPI server:

   ```bash
   uvicorn main:app --reload
   ```

5. Open the interactive API documentation:

   `http://127.0.0.1:8000/docs`

## Development Roadmap

- [x] Milestone 1: Python machine dictionaries and terminal application
- [x] Milestone 2: Machine monitoring and status classification
- [x] Milestone 3: CSV data storage and history
- [x] Milestone 4: FastAPI REST API
- [x] Milestone 5: Machine refresh and CSV persistence
- [x] Milestone 6: Machine summary endpoint
- [x] Milestone 7: API integration testing
- [x] Milestone 8: GitHub documentation and repository cleanup
- [x] Milestone 9: SQLite database integration
- [ ] Milestone 10: Web monitoring dashboard
- [ ] Milestone 11: Automated testing and deployment

## Project Status

**Functional backend prototype — Active development**

The application currently supports simulated equipment monitoring, machine status classification, REST API operations, CSV persistence, and machine status summaries.

Future development will focus on database integration, frontend visualization, automated testing, and deployment.
