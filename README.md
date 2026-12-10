# 👥 HR Analytics — Employee Attrition

**English** | [Tiếng Việt](README.vi.md)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=for-the-badge)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)

## 🎯 Business problem

Analyze employee attrition and identify priority workforce segments to inform retention strategies.

| Employee profiles | Recorded exits | Sample attrition rate | Profiles without recorded exits |
|:---:|:---:|:---:|:---:|
| **4,410** | **711** | **16.12%** | **3,699** |

## 📂 Data and processing

Five sample CSV files contain employee information, employee and manager surveys, and clock-in/clock-out records. Python/Pandas normalizes the sources; SQL Server integrates them by EmployeeID through dbo.EmployeeAnalysis. The SQL output is checked against the Pandas implementation.

[Download the full project and sample data (ZIP)](hr-attrition-analytics.zip)

## 📊 Power BI dashboard

[Power BI report (.pbix)](HR_final.pbix) · [PDF report](HR_final.pdf)

### 01. Workforce Overview
Workforce composition, attrition and departmental patterns.
![Workforce Overview](01-workforce-overview.png)

### 02. Attrition Drivers
Travel, commute, workload and compensation patterns.
![Attrition Drivers](02-attrition-drivers.png)

### 03. Employee Experience
Job satisfaction, environment, involvement and work-life balance.
![Employee Experience](03-employee-experience.png)

### 04. Employee Segmentation
Multivariate cohorts by exit rate, volume and sample size.
![Employee Segmentation](04-employee-segmentation.png)

### 05. Retention Strategy & What-if Analysis
Evidence-informed actions and financial scenarios based on assumed reductions, cost per exit and budget.
![Retention Strategy](05-retention-strategy.png)

### 06. Predictive Analytics
Model comparison, ROC curves, feature importance and confusion matrices.
![Predictive Analytics](06-predictive-analytics.png)

## 🔎 Key findings

| Segment | Exits / profiles | Attrition rate | Suggested action |
|---|---:|---:|---|
| Early tenure (0–1 years) | 225/645 | 34.9% | Pilot onboarding and mentoring |
| Long working days + frequent travel | 69/160 | 43.1% | Review workload and schedules |
| Low job and environment satisfaction | 60/158 | 38.0% | Investigate workplace concerns |

These are descriptive associations, not proven causal effects. Cohorts may overlap; groups below 50 profiles are flagged.

## 🤖 Predictive evaluation

The test set contains 883 profiles and 125 exits. Grouped splitting reduces leakage from repeated profiles. Random Forest was selected using cross-validation average precision (AP).

| Model | CV AP | Test AP | Test ROC-AUC | Recall (0.50) |
|---|---:|---:|---:|---:|
| Random Forest | 0.329 | 0.375 | 0.714 | 30.4% |
| Logistic Regression | 0.321 | 0.290 | 0.703 | 65.6% |
| HistGradientBoosting | 0.291 | 0.392 | 0.711 | 37.6% |
| Decision Tree | 0.244 | 0.268 | 0.604 | 48.8% |

![Precision–Recall](precision_recall.png)

Models have limited predictive signal and are for retrospective research, not individual employment decisions.

## 🗂️ Project structure

The ZIP archive contains data/, sql/, src/, results/, power-bi/ and screenshots/, including source datasets, scripts, analytical outputs and the final dashboard.

## ⚙️ Reproduction

Open the PBIX in Power BI Desktop. After extracting the ZIP, install the dependencies:

```bash
pip install -r requirements.txt
python src/analyze.py --server "<SQL Server instance>"
python src/business.py --verify-raw
```

SQL Server requires ODBC Driver 18 and appropriate Windows Authentication. Use `python src/analyze.py --local` for Pandas-only reproduction. Power BI build scripts require the original PBIP project structure.

## 📝 Conclusion

This project combines data integration, business analysis and visualization to prioritize retention investigations. What-if and predictive analytics supplement rather than replace measured intervention outcomes and management judgment.
