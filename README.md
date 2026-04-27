# 🎓 Student Performance Prediction
### A Complete Data Analytics Project

---

## 📁 Project Structure

```
student_performance_project/
│
├── data/
│   ├── generate_data.py          ← Script to generate synthetic dataset
│   └── student_performance.csv   ← 500-row dataset (auto-generated)
│
├── analysis.py                   ← Main Python analysis (ALL topics covered)
│
├── sql/
│   ├── student_performance.sql   ← Full SQL script (DDL + DML + Queries + Views)
│   └── python_sql_connection.py  ← Python ↔ MySQL connection scripts
│
├── powerbi_notes/
│   └── powerbi_guide.md          ← Power BI setup, visuals & DAX measures
│
└── outputs/                      ← Auto-generated charts & figures
    ├── fig1_distributions.png
    ├── fig2_correlation_heatmap.png
    ├── fig3_categorical_analysis.png
    ├── fig4_scatter_study_score.png
    ├── fig5_linear_regression.png
    └── fig6_logistic_regression.png
```

---

## 🗂️ Dataset — Features

| Column | Type | Description |
|---|---|---|
| student_id | str | Unique student ID |
| gender | str | Male / Female |
| age | int | 15–18 years |
| parental_education | str | High School / Some College / Bachelor's / Master's |
| internet_access | str | Yes / No |
| extra_tutoring | str | Yes / No |
| activities | str | Yes / No |
| study_hours_per_day | float | 1–12 hours |
| attendance_percentage | float | 40–100 % |
| previous_score | float | 20–100 |
| sleep_hours | float | 4–10 hours |
| health_score | int | 1–10 |
| final_score | float | **Target — Linear Regression** |
| result | str | Pass / Fail — **Target — Logistic Regression** |

---

## 🔧 Topics Covered

| # | Topic | Where Used |
|---|---|---|
| 1 | **NumPy** | Statistical summaries, array operations in analysis.py |
| 2 | **Pandas** | Data loading, cleaning, feature engineering in analysis.py |
| 3 | **Matplotlib** | All 6 chart figures in outputs/ |
| 4 | **Seaborn** | Heatmap, boxplots, barplots, scatter in analysis.py |
| 5 | **Linear Regression** | Predict final_score (R²=0.61) in analysis.py |
| 6 | **Logistic Regression** | Predict Pass/Fail (Acc=74%) in analysis.py |
| 7 | **SQL** | DDL, DML, JOINs, GROUP BY, Views in sql/ |
| 8 | **Python ↔ SQL** | Full two-way connection in sql/python_sql_connection.py |
| 9 | **Power BI** | Dashboard, DAX measures in powerbi_notes/ |

---

## ⚡ Quick Start

### Step 1 — Generate Dataset
```bash
cd data/
python generate_data.py
```

### Step 2 — Run Full Analysis
```bash
python analysis.py
```

### Step 3 — Set Up SQL Database
```sql
-- In MySQL Workbench or terminal:
source sql/student_performance.sql
```

### Step 4 — Connect Python to SQL
```bash
# Edit DB_CONFIG in the file first!
python sql/python_sql_connection.py
```

### Step 5 — Power BI
Open Power BI Desktop → Get Data → CSV or MySQL  
Follow: powerbi_notes/powerbi_guide.md

---

## 📊 Model Results

| Model | Task | Metric | Score |
|---|---|---|---|
| Linear Regression | Predict Final Score | R² | 0.61 |
| Linear Regression | Predict Final Score | MAE | 6.47 |
| Logistic Regression | Predict Pass/Fail | Accuracy | 74% |
| Logistic Regression | Predict Pass/Fail | AUC | ~0.79 |

---

## 🔑 Key Insights
- Previous Score is the strongest predictor of final score
- Study hours have a significant positive impact (+3.99 per scaled unit)
- Extra tutoring improves average score by ~5 points
- Students with internet access outperform those without
- Parental education level shows a clear positive trend with performance

---

## 🛠️ Requirements
```
pip install numpy pandas matplotlib seaborn scikit-learn
pip install mysql-connector-python sqlalchemy
```
