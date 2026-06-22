<div align="center">

# Studyflow — Exam Planner and Burnout Tracker

### AI-scheduled study plans with real-time burnout monitoring, built with FastAPI and MySQL

![Python](https://img.shields.io/badge/Python-6E40C9?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-6E40C9?style=for-the-badge&logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-6E40C9?style=for-the-badge&logo=mysql&logoColor=white)

</div>

---

## About

Studyflow is a study management system that generates a personalised day-by-day exam schedule based on your exam date, difficulty level, topic count, and available daily hours. Alongside that, it tracks your daily work hours, sleep, and stress to compute a burnout risk score and flag when you are heading toward exhaustion.

Built as a Software Construction and Development course project (6th semester, University of Lahore).

---

## Features

- **Exam scheduler** — input subject, exam date, difficulty (1–5), number of topics, and daily hours; the algorithm generates a day-by-day study schedule with front-loaded distribution and a buffer review day before the exam
- **Progress tracking** — mark completed topics and the schedule regenerates around what remains
- **Daily logs** — log work hours, sleep hours, and stress level (1–10) per day
- **Burnout score** — calculated per log entry using a weighted formula across work, sleep, and stress
- **Risk classification** — LOW / MEDIUM / HIGH risk flags based on rolling burnout score
- **Dashboard** — combined view of all subjects, recent logs, and 7-day average burnout
- **Authentication** — register and login with SHA-256 hashed passwords

---

## Burnout Score Formula

The burnout score (0–100) is calculated from three weighted components:

| Component | Weight |
|---|---|
| Work hours | 40% |
| Sleep deficit (below 7 hrs) | 35% |
| Stress level (1–10 scale) | 25% |

Scores above 75 are classified HIGH risk, 45–74 as MEDIUM, and below 45 as LOW.

---

## Study Plan Algorithm

The schedule generator in `algorithms.py`:

- Calculates days remaining until the exam date
- Applies a difficulty multiplier (1 = easy at 0.5x, 5 = hardest at 1.6x) to determine topics per hour
- Front-loads the first 60% of days with a 1.2x load factor for earlier coverage
- Scales all daily targets down if total capacity is less than total topics
- Reserves the final day as a light buffer review session

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python · FastAPI · Uvicorn |
| Frontend | HTML · CSS · JavaScript |
| Database | MySQL |
| Auth | SHA-256 password hashing |

---

## Getting Started

```bash
# Clone the repository
git clone https://github.com/SomiaKhan-eng/studyflow.git
cd studyflow

# Create and activate a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your MySQL credentials

# Import the database schema
# Run studyflow_db.sql in MySQL Workbench or CLI

# Start the server
uvicorn main:app --reload
```

Then open `http://localhost:8000` in your browser.

> Never commit your real `.env` file — it is excluded via `.gitignore`. Use `.env.example` as the template.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/register` | Register a new user |
| POST | `/api/login` | Login |
| POST | `/api/subjects` | Add a subject with auto-generated plan |
| GET | `/api/subjects/{user_id}` | Get all subjects for a user |
| PUT | `/api/subjects/{subject_id}` | Update subject and regenerate plan |
| PATCH | `/api/subjects/{subject_id}/progress` | Update completed topics |
| DELETE | `/api/subjects/{subject_id}` | Delete a subject |
| POST | `/api/logs` | Add a daily log entry |
| GET | `/api/logs/{user_id}` | Get last 14 log entries |
| PUT | `/api/logs/{log_id}` | Update a log entry |
| DELETE | `/api/logs/{log_id}` | Delete a log entry |
| GET | `/api/dashboard/{user_id}` | Full dashboard data |

---

## Project Structure

```
studyflow/
├── main.py               # FastAPI application, all routes
├── algorithms.py         # Study plan generator and burnout score calculator
├── studyflow_db.sql      # MySQL database schema
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variable template
├── .gitignore
└── static/
    ├── Landing.html      # Landing page
    ├── index.html        # Login page
    ├── dashboard.html    # Dashboard
    ├── subjects.html     # Subject management
    ├── logs.html         # Daily logs
    └── style.css
```

---

## Author

**Somia Khan** — [GitHub](https://github.com/SomiaKhan-eng)
