from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import mysql.connector
import hashlib
import json
import os
from datetime import date
from dotenv import load_dotenv
from algorithms import generate_study_plan, calculate_burnout_score

load_dotenv()

app = FastAPI()

def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "studyflow_db")
    )
    return connection

class User(BaseModel):
    username: str
    email: str
    password: str

class LoginUser(BaseModel):
    email: str
    password: str

class Subject(BaseModel):
    user_id: int
    name: str
    exam_date: str
    difficulty: int
    total_topics: int
    daily_hours: float

class UpdateSubject(BaseModel):
    name: str
    exam_date: str
    difficulty: int
    total_topics: int
    daily_hours: float

class Progress(BaseModel):
    completed_topics: int

class DailyLog(BaseModel):
    user_id: int
    log_date: str
    work_hours: float
    sleep_hours: float
    stress_level: int

class UpdateLog(BaseModel):
    work_hours: float
    sleep_hours: float
    stress_level: int

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_risk(score):
    if score >= 75:
        return "HIGH"
    elif score >= 45:
        return "MEDIUM"
    else:
        return "LOW"


@app.post("/api/register")
def register(user: User):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email = %s", (user.email,))
    existing = cursor.fetchone()
    if existing:
        cursor.close()
        conn.close()
        return {"error": "Email already registered"}
    hashed = hash_password(user.password)
    cursor.execute(
        "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
        (user.username, user.email, hashed)
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return {"message": "Registered successfully", "user_id": new_id}

@app.post("/api/login")
def login(user: LoginUser):
    conn = get_connection()
    cursor = conn.cursor()
    hashed = hash_password(user.password)
    cursor.execute(
        "SELECT id, username, email FROM users WHERE email = %s AND password = %s",
        (user.email, hashed)
    )
    found = cursor.fetchone()
    cursor.close()
    conn.close()
    if found:
        return {"message": "Login successful", "user": {"id": found[0], "username": found[1], "email": found[2]}}
    else:
        return {"error": "Invalid email or password"}


@app.post("/api/subjects")
def add_subject(subject: Subject):
    conn = get_connection()
    cursor = conn.cursor()
    plan = generate_study_plan(subject.exam_date, subject.difficulty, subject.total_topics, subject.daily_hours)
    cursor.execute(
        "INSERT INTO subjects (user_id, name, exam_date, difficulty, total_topics, completed_topics, daily_hours, plan_json) VALUES (%s, %s, %s, %s, %s, 0, %s, %s)",
        (subject.user_id, subject.name, subject.exam_date, subject.difficulty, subject.total_topics, subject.daily_hours, json.dumps(plan))
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return {"message": "Subject added successfully", "subject_id": new_id, "plan": plan}

@app.get("/api/subjects/{user_id}")
def get_subjects(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_id, name, exam_date, difficulty, total_topics, completed_topics, daily_hours, plan_json FROM subjects WHERE user_id = %s ORDER BY exam_date ASC", (user_id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    subjects = []
    for r in rows:
        subjects.append({
            "id": r[0], "user_id": r[1], "name": r[2],
            "exam_date": str(r[3]), "difficulty": r[4],
            "total_topics": r[5], "completed_topics": r[6],
            "daily_hours": r[7], "plan_json": r[8]
        })
    return subjects

@app.put("/api/subjects/{subject_id}")
def update_subject(subject_id: int, subject: UpdateSubject):
    conn = get_connection()
    cursor = conn.cursor()
    plan = generate_study_plan(subject.exam_date, subject.difficulty, subject.total_topics, subject.daily_hours)
    cursor.execute(
        "UPDATE subjects SET name=%s, exam_date=%s, difficulty=%s, total_topics=%s, daily_hours=%s, plan_json=%s WHERE id=%s",
        (subject.name, subject.exam_date, subject.difficulty, subject.total_topics, subject.daily_hours, json.dumps(plan), subject_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Subject updated successfully", "plan": plan}

@app.delete("/api/subjects/{subject_id}")
def delete_subject(subject_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM subjects WHERE id = %s", (subject_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Subject deleted successfully"}

@app.patch("/api/subjects/{subject_id}/progress")
def update_progress(subject_id: int, progress: Progress):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT exam_date, difficulty, total_topics, daily_hours FROM subjects WHERE id = %s", (subject_id,))
    row = cursor.fetchone()
    if not row:
        cursor.close()
        conn.close()
        return {"error": "Subject not found"}
    remaining = row[2] - progress.completed_topics
    plan = generate_study_plan(str(row[0]), row[1], remaining if remaining > 0 else 0, row[3])
    cursor.execute(
        "UPDATE subjects SET completed_topics=%s, plan_json=%s WHERE id=%s",
        (progress.completed_topics, json.dumps(plan), subject_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Progress updated", "remaining_topics": remaining, "plan": plan}

@app.post("/api/logs")
def add_log(log: DailyLog):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM daily_logs WHERE user_id=%s AND log_date=%s", (log.user_id, log.log_date))
    existing = cursor.fetchone()
    if existing:
        cursor.close()
        conn.close()
        return {"error": "Log for this date already exists"}
    burnout = calculate_burnout_score(log.work_hours, log.sleep_hours, log.stress_level)
    cursor.execute(
        "INSERT INTO daily_logs (user_id, log_date, work_hours, sleep_hours, stress_level, burnout_score) VALUES (%s, %s, %s, %s, %s, %s)",
        (log.user_id, log.log_date, log.work_hours, log.sleep_hours, log.stress_level, burnout)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Log added successfully", "burnout_score": burnout, "risk_level": get_risk(burnout)}

@app.get("/api/logs/{user_id}")
def get_logs(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_id, log_date, work_hours, sleep_hours, stress_level, burnout_score FROM daily_logs WHERE user_id=%s ORDER BY log_date DESC LIMIT 14", (user_id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    logs = []
    for r in rows:
        logs.append({
            "id": r[0], "user_id": r[1], "log_date": str(r[2]),
            "work_hours": r[3], "sleep_hours": r[4],
            "stress_level": r[5], "burnout_score": r[6],
            "risk_level": get_risk(r[6])
        })
    return logs

@app.put("/api/logs/{log_id}")
def update_log(log_id: int, log: UpdateLog):
    conn = get_connection()
    cursor = conn.cursor()
    burnout = calculate_burnout_score(log.work_hours, log.sleep_hours, log.stress_level)
    cursor.execute(
        "UPDATE daily_logs SET work_hours=%s, sleep_hours=%s, stress_level=%s, burnout_score=%s WHERE id=%s",
        (log.work_hours, log.sleep_hours, log.stress_level, burnout, log_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Log updated successfully", "burnout_score": burnout, "risk_level": get_risk(burnout)}

@app.delete("/api/logs/{log_id}")
def delete_log(log_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM daily_logs WHERE id = %s", (log_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Log deleted successfully"}


@app.get("/api/dashboard/{user_id}")
def dashboard(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, exam_date, difficulty, total_topics, completed_topics, daily_hours, plan_json FROM subjects WHERE user_id=%s ORDER BY exam_date ASC", (user_id,))
    subject_rows = cursor.fetchall()
    subjects = []
    for r in subject_rows:
        subjects.append({
            "id": r[0], "name": r[1], "exam_date": str(r[2]),
            "difficulty": r[3], "total_topics": r[4],
            "completed_topics": r[5], "daily_hours": r[6], "plan_json": r[7]
        })

    cursor.execute("SELECT work_hours, sleep_hours, stress_level, burnout_score, log_date FROM daily_logs WHERE user_id=%s ORDER BY log_date DESC LIMIT 7", (user_id,))
    log_rows = cursor.fetchall()
    logs = []
    for r in log_rows:
        logs.append({
            "work_hours": r[0], "sleep_hours": r[1],
            "stress_level": r[2], "burnout_score": r[3],
            "log_date": str(r[4]), "risk_level": get_risk(r[3])
        })

    cursor.close()
    conn.close()

    avg_burnout = 0
    if logs:
        avg_burnout = round(sum(l["burnout_score"] for l in logs) / len(logs), 1)

    return {
        "subjects": subjects,
        "recent_logs": logs,
        "avg_burnout_score": avg_burnout,
        "overall_risk": get_risk(avg_burnout),
        "total_subjects": len(subjects)
    }


app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_landing():
    return FileResponse("static/landing.html")

@app.get("/login")
def serve_index():
    return FileResponse("static/index.html")

@app.get("/dashboard")
def serve_dashboard():
    return FileResponse("static/dashboard.html")

@app.get("/subjects")
def serve_subjects():
    return FileResponse("static/subjects.html")

@app.get("/logs")
def serve_logs():
    return FileResponse("static/logs.html")

