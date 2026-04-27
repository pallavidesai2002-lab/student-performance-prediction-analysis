# ============================================================
#  STUDENT PERFORMANCE PREDICTION
#  Topics: NumPy, Pandas, Matplotlib, Seaborn,
#          Linear Regression, Logistic Regression
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (
    mean_absolute_error, mean_squared_error, r2_score,
    accuracy_score, confusion_matrix, classification_report,
    roc_curve, auc
)
import warnings
warnings.filterwarnings("ignore")

# ──────────────────────────────────────────────────────────────
# SECTION 1 : LOAD & EXPLORE DATA (Pandas + NumPy)
# ──────────────────────────────────────────────────────────────
print("=" * 60)
print("  STUDENT PERFORMANCE PREDICTION - FULL ANALYSIS")
print("=" * 60)

df = pd.read_csv(r"C:\Users\Pallavi\Downloads\1 Month All Project-20260407T104202Z-3-001\1 Month All Project\Major Project\Student Performance prediction\student_performance.csv")

print("\n── Dataset Shape ──")
print(f"  Rows: {df.shape[0]}  |  Columns: {df.shape[1]}")

print("\n── First 5 Rows ──")
print(df.head())

print("\n── Data Types ──")
print(df.dtypes)

print("\n── Null Values ──")
print(df.isnull().sum())

print("\n── Statistical Summary (NumPy) ──")
numeric_cols = df.select_dtypes(include=np.number).columns
for col in numeric_cols:
    arr = df[col].values
    print(f"  {col:30s}  mean={np.mean(arr):.2f}  std={np.std(arr):.2f}"
          f"  min={np.min(arr):.2f}  max={np.max(arr):.2f}")

print("\n── Pass / Fail Distribution ──")
print(df["result"].value_counts())
print(f"  Pass Rate: {(df['result']=='Pass').mean()*100:.1f}%")

# ──────────────────────────────────────────────────────────────
# SECTION 2 : DATA CLEANING & FEATURE ENGINEERING (Pandas)
# ──────────────────────────────────────────────────────────────
print("\n── Feature Engineering ──")

# Encode binary categorical features
binary_map = {"Yes": 1, "No": 0, "Male": 1, "Female": 0, "Pass": 1, "Fail": 0}
df["gender_enc"]         = df["gender"].map({"Male": 1, "Female": 0})
df["internet_enc"]       = df["internet_access"].map(binary_map)
df["tutoring_enc"]       = df["extra_tutoring"].map(binary_map)
df["activities_enc"]     = df["activities"].map(binary_map)
df["result_enc"]         = df["result"].map(binary_map)

# Ordinal encode parental education
edu_order = {"High School": 0, "Some College": 1, "Bachelor's": 2, "Master's": 3}
df["education_enc"] = df["parental_education"].map(edu_order)

# New derived features
df["study_attendance_ratio"] = (df["study_hours_per_day"] / df["attendance_percentage"]).round(4)
df["score_diff"]             = df["final_score"] - df["previous_score"]
df["performance_band"] = pd.cut(
    df["final_score"],
    bins=[0, 40, 55, 70, 85, 100],
    labels=["Very Low", "Low", "Average", "Good", "Excellent"]
)

print("  New columns added: gender_enc, internet_enc, tutoring_enc,")
print("  activities_enc, result_enc, education_enc,")
print("  study_attendance_ratio, score_diff, performance_band")

# ──────────────────────────────────────────────────────────────
# SECTION 3 : VISUALIZATIONS (Matplotlib + Seaborn)
# ──────────────────────────────────────────────────────────────

palette = sns.color_palette("mako", 8)
plt.rcParams.update({"figure.facecolor": "#f9f9f9", "axes.facecolor": "#f0f0f0"})

# ── Figure 1: Distribution Plots ──
fig, axes = plt.subplots(2, 3, figsize=(16, 9))
fig.suptitle("Student Performance - Distribution Analysis", fontsize=16, fontweight="bold")

sns.histplot(df["final_score"], kde=True, ax=axes[0,0], color=palette[1])
axes[0,0].set_title("Final Score Distribution")

sns.histplot(df["study_hours_per_day"], kde=True, ax=axes[0,1], color=palette[3])
axes[0,1].set_title("Study Hours / Day")

sns.histplot(df["attendance_percentage"], kde=True, ax=axes[0,2], color=palette[5])
axes[0,2].set_title("Attendance %")

sns.boxplot(x="result", y="final_score", data=df, ax=axes[1,0],
            palette={"Pass": "#2ecc71", "Fail": "#e74c3c"})
axes[1,0].set_title("Final Score by Result")

sns.boxplot(x="gender", y="final_score", data=df, ax=axes[1,1], palette="mako")
axes[1,1].set_title("Score by Gender")

df["performance_band"].value_counts().sort_index().plot(
    kind="bar", ax=axes[1,2], color=palette, edgecolor="white")
axes[1,2].set_title("Performance Band Count")
axes[1,2].tick_params(axis="x", rotation=30)

plt.tight_layout()
plt.savefig("fig1_distributions.png", dpi=150)
plt.close()
print("\n  ✅ Saved: fig1_distributions.png")

# ── Figure 2: Correlation Heatmap ──
plt.figure(figsize=(12, 8))
num_df = df[["study_hours_per_day","attendance_percentage","previous_score",
             "sleep_hours","health_score","final_score","education_enc",
             "internet_enc","tutoring_enc","score_diff"]]
corr = num_df.corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm",
            mask=mask, linewidths=0.5, annot_kws={"size": 9})
plt.title("Feature Correlation Heatmap", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig("fig2_correlation_heatmap.png", dpi=150)
plt.close()
print("  ✅ Saved: fig2_correlation_heatmap.png")

# ── Figure 3: Categorical Comparisons ──
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle("Score by Categorical Features", fontsize=14, fontweight="bold")

sns.barplot(x="parental_education", y="final_score", data=df, ax=axes[0],
            palette="mako", order=edu_order.keys())
axes[0].set_title("Parental Education vs Score")
axes[0].tick_params(axis="x", rotation=20)

sns.barplot(x="extra_tutoring", y="final_score", data=df, ax=axes[1],
            palette={"Yes": "#2ecc71", "No": "#e74c3c"})
axes[1].set_title("Extra Tutoring vs Score")

sns.barplot(x="internet_access", y="final_score", data=df, ax=axes[2],
            palette={"Yes": "#3498db", "No": "#e67e22"})
axes[2].set_title("Internet Access vs Score")

plt.tight_layout()
plt.savefig("fig3_categorical_analysis.png", dpi=150)
plt.close()
print("  ✅ Saved: fig3_categorical_analysis.png")

# ── Figure 4: Scatter — Study Hours vs Final Score ──
plt.figure(figsize=(8, 5))
sns.scatterplot(x="study_hours_per_day", y="final_score",
                hue="result", data=df,
                palette={"Pass": "#2ecc71", "Fail": "#e74c3c"},
                alpha=0.7, s=60)
plt.title("Study Hours vs Final Score", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("fig4_scatter_study_score.png", dpi=150)
plt.close()
print("  ✅ Saved: fig4_scatter_study_score.png")

# ──────────────────────────────────────────────────────────────
# SECTION 4 : LINEAR REGRESSION — Predict Final Score
# ──────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  LINEAR REGRESSION — Predict Final Score")
print("=" * 60)

features_lr = ["study_hours_per_day", "attendance_percentage",
               "previous_score", "sleep_hours", "health_score",
               "education_enc", "internet_enc", "tutoring_enc", "activities_enc"]

X_lr = df[features_lr].values
y_lr = df["final_score"].values

X_train_lr, X_test_lr, y_train_lr, y_test_lr = train_test_split(
    X_lr, y_lr, test_size=0.2, random_state=42)

scaler_lr = StandardScaler()
X_train_lr = scaler_lr.fit_transform(X_train_lr)
X_test_lr  = scaler_lr.transform(X_test_lr)

lr_model = LinearRegression()
lr_model.fit(X_train_lr, y_train_lr)
y_pred_lr = lr_model.predict(X_test_lr)

mae  = mean_absolute_error(y_test_lr, y_pred_lr)
rmse = np.sqrt(mean_squared_error(y_test_lr, y_pred_lr))
r2   = r2_score(y_test_lr, y_pred_lr)

print(f"\n  MAE  : {mae:.2f}")
print(f"  RMSE : {rmse:.2f}")
print(f"  R²   : {r2:.4f}")

print("\n  Feature Coefficients:")
for feat, coef in zip(features_lr, lr_model.coef_):
    print(f"    {feat:35s} {coef:+.4f}")

# Actual vs Predicted plot
plt.figure(figsize=(7, 5))
plt.scatter(y_test_lr, y_pred_lr, alpha=0.6, color="#3498db", edgecolors="white", s=60)
plt.plot([y_test_lr.min(), y_test_lr.max()],
         [y_test_lr.min(), y_test_lr.max()], "r--", lw=2)
plt.xlabel("Actual Score")
plt.ylabel("Predicted Score")
plt.title(f"Linear Regression — Actual vs Predicted  (R²={r2:.3f})", fontweight="bold")
plt.tight_layout()
plt.savefig("fig5_linear_regression.png", dpi=150)
plt.close()
print("\n  ✅ Saved: fig5_linear_regression.png")

# ──────────────────────────────────────────────────────────────
# SECTION 5 : LOGISTIC REGRESSION — Predict Pass / Fail
# ──────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  LOGISTIC REGRESSION — Predict Pass / Fail")
print("=" * 60)

features_clf = features_lr  # same features
X_clf = df[features_clf].values
y_clf = df["result_enc"].values

X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(
    X_clf, y_clf, test_size=0.2, random_state=42)

scaler_c = StandardScaler()
X_train_c = scaler_c.fit_transform(X_train_c)
X_test_c  = scaler_c.transform(X_test_c)

clf = LogisticRegression(max_iter=500, random_state=42)
clf.fit(X_train_c, y_train_c)
y_pred_c = clf.predict(X_test_c)
y_prob_c = clf.predict_proba(X_test_c)[:, 1]

acc = accuracy_score(y_test_c, y_pred_c)
print(f"\n  Accuracy: {acc*100:.2f}%")
print("\n  Classification Report:")
print(classification_report(y_test_c, y_pred_c, target_names=["Fail", "Pass"]))

# Confusion Matrix
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

cm = confusion_matrix(y_test_c, y_pred_c)
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=axes[0],
            xticklabels=["Fail", "Pass"], yticklabels=["Fail", "Pass"])
axes[0].set_xlabel("Predicted")
axes[0].set_ylabel("Actual")
axes[0].set_title(f"Confusion Matrix  (Acc={acc*100:.1f}%)", fontweight="bold")

# ROC Curve
fpr, tpr, _ = roc_curve(y_test_c, y_prob_c)
roc_auc = auc(fpr, tpr)
axes[1].plot(fpr, tpr, color="#e74c3c", lw=2, label=f"AUC = {roc_auc:.3f}")
axes[1].plot([0,1],[0,1], "k--", lw=1)
axes[1].set_xlabel("False Positive Rate")
axes[1].set_ylabel("True Positive Rate")
axes[1].set_title("ROC Curve — Logistic Regression", fontweight="bold")
axes[1].legend()

plt.tight_layout()
plt.savefig("fig6_logistic_regression.png", dpi=150)
plt.close()
print("  ✅ Saved: fig6_logistic_regression.png")

print("\n" + "=" * 60)
print("  ALL ANALYSIS COMPLETE ✅")
print("=" * 60)
