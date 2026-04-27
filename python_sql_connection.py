# ============================================================
#  PYTHON ↔ SQL CONNECTION SCRIPT
#  Student Performance Prediction
#
#  REQUIREMENTS:
#    pip install mysql-connector-python pandas sqlalchemy
#
#  SETUP:
#    1. Install MySQL on your machine
#    2. Create the DB by running: student_performance.sql
#    3. Update DB_CONFIG below with your credentials
# ============================================================

import pandas as pd
import numpy as np

# ── MySQL Connector (standard way) ──────────────────────────
try:
    import mysql.connector
    CONNECTOR_AVAILABLE = True
except ImportError:
    CONNECTOR_AVAILABLE = False
    print("⚠️  mysql-connector-python not installed.")
    print("   Run: pip install mysql-connector-python")

# ── SQLAlchemy (for pandas read_sql / to_sql) ───────────────
try:
    from sqlalchemy import create_engine, text
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    print("⚠️  sqlalchemy not installed. Run: pip install sqlalchemy")

# ──────────────────────────────────────────────────────────────
# DATABASE CONFIGURATION — Update these with your credentials
# ──────────────────────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",        # or your MySQL server IP
    "port":     3306,
    "user":     "root",             # your MySQL username
    "password": "your_password",    # your MySQL password
    "database": "student_performance_db"
}

# SQLAlchemy connection string
CONNECTION_STRING = (
    f"mysql+mysqlconnector://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)


# ──────────────────────────────────────────────────────────────
# SECTION A: CONNECT & TEST (mysql.connector)
# ──────────────────────────────────────────────────────────────
def get_connection():
    """Create and return a MySQL connection."""
    conn = mysql.connector.connect(**DB_CONFIG)
    print("✅ Connected to MySQL:", DB_CONFIG["database"])
    return conn


def test_connection():
    """Test the database connection."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DATABASE(), VERSION()")
    db, ver = cursor.fetchone()
    print(f"   Database : {db}")
    print(f"   MySQL Ver: {ver}")
    cursor.close()
    conn.close()


# ──────────────────────────────────────────────────────────────
# SECTION B: PYTHON → SQL (Insert CSV data into database)
# ──────────────────────────────────────────────────────────────
def python_to_sql_bulk_insert():
    """
    Load student_performance.csv and insert all 500 rows
    into the MySQL database using batch insert.
    """
    print("\n── PYTHON → SQL: Bulk Insert ──")

    # Load dataset
    df = pd.read_csv("data/student_performance.csv")
    print(f"  Loaded {len(df)} rows from CSV")

    conn = get_connection()
    cursor = conn.cursor()

    # ── Insert into students table ──
    student_cols = ["student_id","gender","age","parental_education",
                    "internet_access","extra_tutoring","activities"]
    students_data = [tuple(row) for _, row in df[student_cols].iterrows()]

    insert_students = 
        INSERT IGNORE INTO students
            (student_id, gender, age, parental_education,
             internet_access, extra_tutoring, activities)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    
    cursor.executemany(insert_students, students_data)
    print(f"  ✅ Inserted {cursor.rowcount} rows → students table")

    # ── Insert into student_scores table ──
    score_cols = ["student_id","study_hours_per_day","attendance_percentage",
                  "previous_score","sleep_hours","health_score",
                  "final_score","result"]
    scores_data = [tuple(row) for _, row in df[score_cols].iterrows()]

    insert_scores = """
        INSERT INTO student_scores
            (student_id, study_hours_per_day, attendance_percentage,
             previous_score, sleep_hours, health_score, final_score, result)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(insert_scores, scores_data)
    print(f"  ✅ Inserted {cursor.rowcount} rows → student_scores table")

    conn.commit()
    cursor.close()
    conn.close()
    print("  All records committed to database.\n")


def python_to_sql_with_sqlalchemy():
    """
    Alternative: Use SQLAlchemy + pandas to_sql for easy bulk insert.
    """
    print("\n── PYTHON → SQL: Using SQLAlchemy + pandas.to_sql ──")
    engine = create_engine(CONNECTION_STRING)
    df = pd.read_csv("data/student_performance.csv")

    # Insert students
    students_df = df[["student_id","gender","age","parental_education",
                       "internet_access","extra_tutoring","activities"]]
    students_df.to_sql("students", con=engine, if_exists="append",
                       index=False, method="multi", chunksize=100)
    print(f"  ✅ {len(students_df)} rows → students table")

    # Insert scores
    scores_df = df[["student_id","study_hours_per_day","attendance_percentage",
                    "previous_score","sleep_hours","health_score","final_score","result"]]
    scores_df.to_sql("student_scores", con=engine, if_exists="append",
                     index=False, method="multi", chunksize=100)
    print(f"  ✅ {len(scores_df)} rows → student_scores table")
    engine.dispose()


# ──────────────────────────────────────────────────────────────
# SECTION C: SQL → PYTHON (Read queries into DataFrames)
# ──────────────────────────────────────────────────────────────
def sql_to_python_read():
    """
    Run SQL queries and pull results into Pandas DataFrames.
    """
    print("\n── SQL → PYTHON: Reading Data ──")
    engine = create_engine(CONNECTION_STRING)

    # Query 1: Full dashboard view
    query1 = "SELECT * FROM vw_student_dashboard LIMIT 20"
    df_dashboard = pd.read_sql(query1, con=engine)
    print("\n  [1] Student Dashboard (top 20):")
    print(df_dashboard.head())

    # Query 2: Average score by parental education (GROUP BY)
    query2 = """
        SELECT
            s.parental_education,
            COUNT(*)                       AS total,
            ROUND(AVG(sc.final_score), 2)  AS avg_score,
            SUM(CASE WHEN sc.result='Pass' THEN 1 ELSE 0 END) AS pass_count
        FROM students s
        JOIN student_scores sc ON s.student_id = sc.student_id
        GROUP BY s.parental_education
        ORDER BY avg_score DESC
    """
    df_edu = pd.read_sql(query2, con=engine)
    print("\n  [2] Score by Parental Education:")
    print(df_edu)

    # Query 3: Top 5 students
    query3 = """
        SELECT s.student_id, s.gender, sc.study_hours_per_day,
               sc.attendance_percentage, sc.final_score, sc.result
        FROM students s
        JOIN student_scores sc ON s.student_id = sc.student_id
        ORDER BY sc.final_score DESC
        LIMIT 5
    """
    df_top = pd.read_sql(query3, con=engine)
    print("\n  [3] Top 5 Students:")
    print(df_top)

    engine.dispose()
    return df_dashboard, df_edu, df_top


def sql_to_python_with_connector():
    """
    Alternative: Use mysql.connector cursor to fetch data.
    """
    print("\n── SQL → PYTHON: Using mysql.connector ──")
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)  # returns rows as dicts

    # Pass/Fail summary
    cursor.execute("""
        SELECT result,
               COUNT(*) AS count,
               ROUND(AVG(final_score), 2) AS avg_score
        FROM student_scores
        GROUP BY result
    """)
    rows = cursor.fetchall()
    df_summary = pd.DataFrame(rows)
    print("\n  Pass/Fail Summary:")
    print(df_summary)

    # Students at risk (score < 50)
    cursor.execute("""
        SELECT s.student_id, s.gender, s.extra_tutoring,
               sc.study_hours_per_day, sc.attendance_percentage, sc.final_score
        FROM students s
        JOIN student_scores sc ON s.student_id = sc.student_id
        WHERE sc.final_score < 50
        ORDER BY sc.final_score ASC
        LIMIT 10
    """)
    at_risk = cursor.fetchall()
    df_risk = pd.DataFrame(at_risk)
    print("\n  At-Risk Students (score < 50):")
    print(df_risk)

    cursor.close()
    conn.close()
    return df_summary, df_risk


# ──────────────────────────────────────────────────────────────
# SECTION D: INSERT ML PREDICTIONS BACK INTO DATABASE
# ──────────────────────────────────────────────────────────────
def insert_predictions_to_sql(df_predictions: pd.DataFrame):
    """
    After running ML model, insert predicted results back to SQL.
    df_predictions must have: student_id, predicted_score, predicted_result
    """
    print("\n── PYTHON → SQL: Insert ML Predictions ──")
    conn = get_connection()
    cursor = conn.cursor()

    insert_query = """
        INSERT INTO predictions (student_id, predicted_score, predicted_result)
        VALUES (%s, %s, %s)
    """
    data = [
        (row["student_id"], row["predicted_score"], row["predicted_result"])
        for _, row in df_predictions.iterrows()
    ]
    cursor.executemany(insert_query, data)
    conn.commit()
    print(f"  ✅ {cursor.rowcount} prediction records inserted into DB")
    cursor.close()
    conn.close()


def fetch_predictions_from_sql():
    """Retrieve predictions stored in DB back into Python."""
    print("\n── SQL → PYTHON: Fetch Predictions ──")
    engine = create_engine(CONNECTION_STRING)
    query = """
        SELECT p.student_id, p.predicted_score, p.predicted_result,
               sc.final_score AS actual_score, sc.result AS actual_result,
               p.prediction_date
        FROM predictions p
        JOIN student_scores sc ON p.student_id = sc.student_id
        LIMIT 20
    """
    df = pd.read_sql(query, con=engine)
    print(df)
    engine.dispose()
    return df


# ──────────────────────────────────────────────────────────────
# SECTION E: FULL PIPELINE — Run Everything
# ──────────────────────────────────────────────────────────────
def run_full_pipeline():
    """
    End-to-end pipeline:
    CSV → Python → SQL → Python (ML) → SQL (predictions)
    """
    print("=" * 60)
    print("  FULL PYTHON ↔ SQL PIPELINE")
    print("=" * 60)

    # Step 1: Test connection
    print("\n[STEP 1] Test Connection")
    test_connection()

    # Step 2: Insert data from Python to SQL
    print("\n[STEP 2] Python → SQL (Bulk Insert)")
    python_to_sql_bulk_insert()

    # Step 3: Read data from SQL into Python
    print("\n[STEP 3] SQL → Python (Read Data)")
    df_dashboard, df_edu, df_top = sql_to_python_read()

    # Step 4: Run ML model on data fetched from SQL
    print("\n[STEP 4] Run ML Model on SQL data")
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import LabelEncoder, StandardScaler

    engine = create_engine(CONNECTION_STRING)
    df_ml = pd.read_sql("""
        SELECT s.student_id, s.gender, s.internet_access, s.extra_tutoring,
               s.parental_education, sc.study_hours_per_day,
               sc.attendance_percentage, sc.previous_score,
               sc.sleep_hours, sc.health_score, sc.final_score, sc.result
        FROM students s JOIN student_scores sc ON s.student_id=sc.student_id
    """, con=engine)
    engine.dispose()

    # Encode
    edu_map = {"High School":0,"Some College":1,"Bachelor's":2,"Master's":3}
    df_ml["edu_enc"]      = df_ml["parental_education"].map(edu_map)
    df_ml["gender_enc"]   = (df_ml["gender"] == "Male").astype(int)
    df_ml["internet_enc"] = (df_ml["internet_access"] == "Yes").astype(int)
    df_ml["tutoring_enc"] = (df_ml["extra_tutoring"] == "Yes").astype(int)
    df_ml["result_enc"]   = (df_ml["result"] == "Pass").astype(int)

    features = ["study_hours_per_day","attendance_percentage","previous_score",
                "sleep_hours","health_score","edu_enc","internet_enc","tutoring_enc"]
    X = df_ml[features]
    y = df_ml["result_enc"]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = LogisticRegression(max_iter=500)
    model.fit(X_scaled, y)
    df_ml["predicted_result_enc"] = model.predict(X_scaled)
    df_ml["predicted_score"] = model.predict_proba(X_scaled)[:, 1] * 100
    df_ml["predicted_result"] = df_ml["predicted_result_enc"].map({1:"Pass", 0:"Fail"})

    acc = (df_ml["predicted_result"] == df_ml["result"]).mean()
    print(f"  Model Accuracy (training set): {acc*100:.1f}%")

    # Step 5: Insert predictions back to SQL
    print("\n[STEP 5] Python → SQL (Insert Predictions)")
    preds_df = df_ml[["student_id","predicted_score","predicted_result"]]
    insert_predictions_to_sql(preds_df)

    # Step 6: Fetch predictions from SQL
    print("\n[STEP 6] SQL → Python (Fetch Predictions)")
    fetch_predictions_from_sql()

    print("\n" + "=" * 60)
    print("  PIPELINE COMPLETE ✅")
    print("=" * 60)


# ──────────────────────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Comment/uncomment as needed:

    # test_connection()
    # python_to_sql_bulk_insert()
    # sql_to_python_read()
    # sql_to_python_with_connector()
    # run_full_pipeline()

    print("🔧 Update DB_CONFIG at the top of this file,")
    print("   then uncomment the function you want to run.")
    print("\n   Available functions:")
    print("   • test_connection()")
    print("   • python_to_sql_bulk_insert()")
    print("   • python_to_sql_with_sqlalchemy()")
    print("   • sql_to_python_read()")
    print("   • sql_to_python_with_connector()")
    print("   • insert_predictions_to_sql(df)")
    print("   • run_full_pipeline()  ← runs everything end-to-end")
