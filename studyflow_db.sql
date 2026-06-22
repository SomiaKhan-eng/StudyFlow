DROP DATABASE IF EXISTS studyflow_db;
CREATE DATABASE studyflow_db;
USE studyflow_db;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(150) NOT NULL,
    exam_date DATE NOT NULL,
    difficulty INT DEFAULT 3,
    total_topics INT DEFAULT 10,
    completed_topics INT DEFAULT 0,
    daily_hours FLOAT DEFAULT 2.0,
    plan_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE daily_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    log_date DATE NOT NULL,
    work_hours FLOAT NOT NULL,
    sleep_hours FLOAT NOT NULL,
    stress_level INT NOT NULL,
    burnout_score FLOAT DEFAULT 0,
    UNIQUE KEY unique_user_date (user_id, log_date),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

SELECT * FROM users;
SELECT * FROM subjects;
SELECT * FROM daily_logs;