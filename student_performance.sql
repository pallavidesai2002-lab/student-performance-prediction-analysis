-- ============================================================
--  STUDENT PERFORMANCE PREDICTION — SQL SCRIPT
--  Database: student_performance_db
--  Topics: CREATE, INSERT, SELECT, WHERE, GROUP BY,
--          ORDER BY, JOIN, Aggregate Functions, Views
-- ============================================================

-- Step 1: Create and use the database
CREATE DATABASE IF NOT EXISTS student_performance_db;
USE student_performance_db;

-- ──────────────────────────────────────────────────────────────
-- TABLE CREATION
-- ──────────────────────────────────────────────────────────────

-- Drop tables if they exist (for clean re-runs)
DROP TABLE IF EXISTS predictions;
DROP TABLE IF EXISTS student_scores;
DROP TABLE IF EXISTS students;

-- Table 1: Student Demographics
CREATE TABLE students (
    student_id      VARCHAR(10) PRIMARY KEY,
    gender          VARCHAR(10),
    age             INT,
    parental_education VARCHAR(30),
    internet_access VARCHAR(5),
    extra_tutoring  VARCHAR(5),
    activities      VARCHAR(5)
);

-- Table 2: Student Academic Scores & Habits
CREATE TABLE student_scores (
    score_id            INT AUTO_INCREMENT PRIMARY KEY,
    student_id          VARCHAR(10),
    study_hours_per_day DECIMAL(4,1),
    attendance_percentage DECIMAL(5,1),
    previous_score      DECIMAL(5,1),
    sleep_hours         DECIMAL(4,1),
    health_score        INT,
    final_score         DECIMAL(5,1),
    result              VARCHAR(10),
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

-- Table 3: Model Predictions (to be populated by Python)
CREATE TABLE predictions (
    pred_id             INT AUTO_INCREMENT PRIMARY KEY,
    student_id          VARCHAR(10),
    predicted_score     DECIMAL(5,1),
    predicted_result    VARCHAR(10),
    prediction_date     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

-- ──────────────────────────────────────────────────────────────
-- SAMPLE DATA INSERTS (10 students — Python inserts the rest)
-- ──────────────────────────────────────────────────────────────

INSERT INTO students VALUES
  ('STU0001','Male',   16,'High School',    'Yes','No', 'Yes'),
  ('STU0002','Female', 17,'Some College',   'Yes','Yes','No' ),
  ('STU0003','Female', 15,'Bachelor''s',    'No', 'No', 'Yes'),
  ('STU0004','Female', 15,'Master''s',      'Yes','Yes','Yes'),
  ('STU0005','Male',   15,'High School',    'No', 'No', 'No' ),
  ('STU0006','Male',   18,'Bachelor''s',    'Yes','No', 'No' ),
  ('STU0007','Female', 16,'Some College',   'Yes','Yes','Yes'),
  ('STU0008','Male',   17,'High School',    'No', 'No', 'Yes'),
  ('STU0009','Female', 18,'Master''s',      'Yes','Yes','No' ),
  ('STU0010','Male',   16,'Bachelor''s',    'Yes','No', 'Yes');

INSERT INTO student_scores (student_id,study_hours_per_day,attendance_percentage,
                             previous_score,sleep_hours,health_score,final_score,result)
VALUES
  ('STU0001', 3.5, 72.0, 58.0, 6.5, 5, 55.4, 'Fail'),
  ('STU0002', 4.2, 68.0, 52.0, 7.0, 3, 53.5, 'Fail'),
  ('STU0003', 6.1, 88.0, 72.0, 8.0, 7, 67.4, 'Pass'),
  ('STU0004', 5.8, 91.0, 69.0, 7.5, 6, 60.1, 'Pass'),
  ('STU0005', 2.9, 55.0, 48.0, 6.0, 4, 61.9, 'Pass'),
  ('STU0006', 7.0, 95.0, 81.0, 8.0, 9, 78.3, 'Pass'),
  ('STU0007', 3.0, 60.0, 44.0, 5.5, 2, 48.7, 'Fail'),
  ('STU0008', 4.5, 75.0, 63.0, 7.2, 6, 62.0, 'Pass'),
  ('STU0009', 8.0, 97.0, 89.0, 7.0, 8, 85.1, 'Pass'),
  ('STU0010', 2.0, 50.0, 40.0, 6.0, 3, 42.5, 'Fail');

-- ──────────────────────────────────────────────────────────────
-- SQL QUERIES FOR ANALYSIS
-- ──────────────────────────────────────────────────────────────

-- Q1: Full student profile (JOIN)
SELECT
    s.student_id,
    s.gender,
    s.age,
    s.parental_education,
    s.internet_access,
    s.extra_tutoring,
    sc.study_hours_per_day,
    sc.attendance_percentage,
    sc.previous_score,
    sc.final_score,
    sc.result
FROM students s
JOIN student_scores sc ON s.student_id = sc.student_id
ORDER BY sc.final_score DESC;

-- Q2: Average final score by parental education
SELECT
    s.parental_education,
    COUNT(*)                        AS total_students,
    ROUND(AVG(sc.final_score), 2)   AS avg_final_score,
    ROUND(AVG(sc.study_hours_per_day), 2) AS avg_study_hours,
    SUM(CASE WHEN sc.result = 'Pass' THEN 1 ELSE 0 END) AS pass_count,
    SUM(CASE WHEN sc.result = 'Fail' THEN 1 ELSE 0 END) AS fail_count
FROM students s
JOIN student_scores sc ON s.student_id = sc.student_id
GROUP BY s.parental_education
ORDER BY avg_final_score DESC;

-- Q3: Pass/Fail count by gender
SELECT
    s.gender,
    sc.result,
    COUNT(*) AS count,
    ROUND(AVG(sc.final_score), 2) AS avg_score
FROM students s
JOIN student_scores sc ON s.student_id = sc.student_id
GROUP BY s.gender, sc.result
ORDER BY s.gender, sc.result;

-- Q4: Top 10 scoring students
SELECT
    s.student_id,
    s.gender,
    sc.study_hours_per_day,
    sc.attendance_percentage,
    sc.final_score
FROM students s
JOIN student_scores sc ON s.student_id = sc.student_id
ORDER BY sc.final_score DESC
LIMIT 10;

-- Q5: Students with attendance below 60% who still passed
SELECT
    s.student_id, s.gender,
    sc.attendance_percentage,
    sc.study_hours_per_day,
    sc.final_score,
    sc.result
FROM students s
JOIN student_scores sc ON s.student_id = sc.student_id
WHERE sc.attendance_percentage < 60
  AND sc.result = 'Pass';

-- Q6: Impact of tutoring — average score comparison
SELECT
    s.extra_tutoring,
    COUNT(*)                        AS students,
    ROUND(AVG(sc.final_score), 2)   AS avg_score,
    ROUND(MIN(sc.final_score), 2)   AS min_score,
    ROUND(MAX(sc.final_score), 2)   AS max_score
FROM students s
JOIN student_scores sc ON s.student_id = sc.student_id
GROUP BY s.extra_tutoring;

-- ──────────────────────────────────────────────────────────────
-- VIEWS
-- ──────────────────────────────────────────────────────────────

-- View: Full student dashboard
CREATE OR REPLACE VIEW vw_student_dashboard AS
SELECT
    s.student_id,
    s.gender,
    s.parental_education,
    s.internet_access,
    s.extra_tutoring,
    sc.study_hours_per_day,
    sc.attendance_percentage,
    sc.previous_score,
    sc.final_score,
    sc.result,
    CASE
        WHEN sc.final_score >= 85 THEN 'Excellent'
        WHEN sc.final_score >= 70 THEN 'Good'
        WHEN sc.final_score >= 60 THEN 'Average'
        WHEN sc.final_score >= 40 THEN 'Low'
        ELSE 'Very Low'
    END AS performance_band
FROM students s
JOIN student_scores sc ON s.student_id = sc.student_id;

-- View: Pass rate summary
CREATE OR REPLACE VIEW vw_pass_rate_summary AS
SELECT
    result,
    COUNT(*) AS count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM student_scores), 1) AS percentage
FROM student_scores
GROUP BY result;

-- Query the view
SELECT * FROM vw_student_dashboard ORDER BY final_score DESC LIMIT 20;
SELECT * FROM vw_pass_rate_summary;
