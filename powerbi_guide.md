# ============================================================
#  POWER BI GUIDE — Student Performance Prediction
#  Steps to connect, model, and visualize in Power BI
# ============================================================

## HOW TO CONNECT POWER BI TO YOUR DATA

### Option A: Connect to CSV File
1. Open Power BI Desktop
2. Click "Get Data" → "Text/CSV"
3. Browse to: student_performance.csv
4. Click "Load" or "Transform Data" for cleaning first

### Option B: Connect to MySQL Database
1. Click "Get Data" → "MySQL Database"
2. Server: localhost  |  Database: student_performance_db
3. Enter your MySQL credentials
4. Select tables: students, student_scores, predictions
5. Click "Load"

---

## DATA MODEL (Relationships)
- students[student_id]  1:1  student_scores[student_id]
- students[student_id]  1:1  predictions[student_id]

---

## RECOMMENDED VISUALS

### Page 1 — Overview Dashboard
| Visual Type        | Fields                              |
|--------------------|-------------------------------------|
| Card               | Total Students (COUNT student_id)   |
| Card               | Pass Rate %                         |
| Card               | Avg Final Score                     |
| Donut Chart        | result (Pass/Fail)                  |
| Bar Chart          | parental_education vs avg_score     |
| Line/Area Chart    | final_score distribution            |

### Page 2 — Score Analysis
| Visual Type        | Fields                              |
|--------------------|-------------------------------------|
| Scatter Plot       | study_hours_per_day vs final_score  |
| Box Plot           | gender vs final_score               |
| Clustered Bar      | extra_tutoring vs avg final_score   |
| Heat Map/Matrix    | attendance_pct bins vs score bins   |

### Page 3 — Prediction Results
| Visual Type        | Fields                                        |
|--------------------|-----------------------------------------------|
| Table              | student_id, actual_result, predicted_result   |
| Clustered Bar      | Correct vs Incorrect predictions count        |
| Gauge              | Overall model accuracy %                      |
| Slicer             | Filter by result / gender / education         |

---

## DAX MEASURES

### Basic Measures

```dax
-- Total Students
Total Students = COUNTROWS(student_scores)

-- Pass Count
Pass Count = CALCULATE(COUNTROWS(student_scores), student_scores[result] = "Pass")

-- Fail Count
Fail Count = CALCULATE(COUNTROWS(student_scores), student_scores[result] = "Fail")

-- Pass Rate %
Pass Rate % = DIVIDE([Pass Count], [Total Students], 0) * 100

-- Average Final Score
Avg Final Score = AVERAGE(student_scores[final_score])

-- Average Study Hours
Avg Study Hours = AVERAGE(student_scores[study_hours_per_day])

-- Average Attendance
Avg Attendance % = AVERAGE(student_scores[attendance_percentage])
```

### Advanced Measures

```dax
-- Score Improvement (Final - Previous)
Avg Score Improvement =
    AVERAGE(student_scores[final_score]) - AVERAGE(student_scores[previous_score])

-- Pass Rate by Gender
Pass Rate by Gender =
    DIVIDE(
        CALCULATE(COUNTROWS(student_scores), student_scores[result] = "Pass"),
        COUNTROWS(student_scores),
        0
    ) * 100

-- Students At Risk (score < 50)
At Risk Students =
    CALCULATE(
        COUNTROWS(student_scores),
        student_scores[final_score] < 50
    )

-- Performance Band (Calculated Column in Power Query / DAX)
Performance Band =
    SWITCH(
        TRUE(),
        student_scores[final_score] >= 85, "Excellent",
        student_scores[final_score] >= 70, "Good",
        student_scores[final_score] >= 60, "Average",
        student_scores[final_score] >= 40, "Low",
        "Very Low"
    )

-- Model Accuracy % (from predictions table)
Model Accuracy % =
    DIVIDE(
        CALCULATE(
            COUNTROWS(predictions),
            predictions[predicted_result] = student_scores[result]
        ),
        COUNTROWS(predictions),
        0
    ) * 100
```

---

## SLICERS TO ADD (Filters)
- Gender
- Parental Education (dropdown)
- Result (Pass / Fail)
- Internet Access (Yes / No)
- Extra Tutoring (Yes / No)
- Performance Band

---

## POWER BI TIPS
- Use "Conditional Formatting" on the final_score column
  (Red → Yellow → Green based on value range)
- Add a "Drill Through" page for individual student details
- Use "Q&A Visual" so users can type natural language queries
- Export visuals: File → Export → PDF or PowerPoint
