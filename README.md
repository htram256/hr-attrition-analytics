# 👥 HR Analytics — Employee Attrition

**English** | [Tiếng Việt](README.vi.md)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=for-the-badge)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)

## 🎯 Project overview

An HR analytics case study exploring employee attrition, workforce segmentation and retention planning. The project combines SQL Server data integration, Python analysis and an interactive Power BI report to answer three business questions:

- Which workforce segments show elevated attrition rates?
- Which groups should HR investigate first, considering both rate and volume?
- How can retention scenarios and predictive evaluation support decision-making?

| Employee profiles | Recorded exits | Sample attrition rate | No recorded exit |
|:---:|:---:|:---:|:---:|
| **4,410** | **711** | **16.12%** | **3,699** |

## 📂 Dataset

| Source | Description |
|---|---|
| general_data.csv | Employee demographics, job characteristics and attrition |
| employee_survey_data.csv | Job and environment satisfaction, work-life balance |
| manager_survey_data.csv | Job involvement and performance rating |
| in_time.csv.gz / out_time.csv.gz | Clock-in and clock-out records |
| data_dictionary.xlsx | Data dictionary |

The attendance files have 261 date columns in 2015. The data audit records **1,041,930 valid clock-in/out pairs**. The attendance CSVs are compressed losslessly in the repository; extract them to their original CSV names before running the scripts.

## 🛠️ Tools & analytical approach

| Tool | Application |
|---|---|
| SQL Server | Integrate source tables by EmployeeID using dbo.EmployeeAnalysis and analytical queries |
| Python / Pandas | Normalize source records, validate the SQL output, investigate attrition and export results |
| Power BI / DAX | Interactive KPI reporting, cohort comparisons and retention what-if scenarios |
| scikit-learn | Compare four classification models and evaluate performance |

Source checks and missing values are documented in [data_audit.json](results/data_audit.json). The analysis is retrospective and does not establish causal effects.

## 📊 Power BI dashboard

[Power BI report (.pbix)](power-bi/HR_final.pbix) · [PDF report](power-bi/HR_final.pdf)

### 01. Workforce Overview
Compare headcount, attrition and workforce composition across departments and demographic groups.

![Workforce Overview](screenshots/01-workforce-overview.png)

### 02. Attrition Drivers
Examine travel, commute, working hours, compensation and career-related patterns.

![Attrition Drivers](screenshots/02-attrition-drivers.png)

### 03. Employee Experience
Explore job satisfaction, work environment, engagement and work-life balance.

![Employee Experience](screenshots/03-employee-experience.png)

### 04. Employee Segmentation
Compare combined workforce characteristics using cohort size, exit counts and rates.

![Employee Segmentation](screenshots/04-employee-segmentation.png)

### 05. Retention Strategy & What-if Analysis
Link evidence to action and evaluate hypothetical savings under different reduction, cost-per-exit and budget assumptions.

![Retention Strategy](screenshots/05-retention-strategy.png)

### 06. Predictive Analytics
Compare model performance, ROC curves, feature importance and confusion matrices.

![Predictive Analytics](screenshots/06-predictive-analytics.png)

## 🔎 Key findings

| Segment | Exits / profiles | Attrition rate | Suggested action |
|---|---:|---:|---|
| Early tenure (0–1 years) | 225/645 | **34.9%** | Pilot onboarding and mentoring |
| Long working days + frequent travel | 69/160 | **43.1%** | Review workload and scheduling |
| Low job and environment satisfaction | 60/158 | **38.0%** | Investigate workplace concerns |

### Business interpretation

- **Early tenure:** the 0–1 year group is 18.8 percentage points above the overall sample rate, with 225 recorded exits.
- **Working conditions:** recorded daily hours average 8.32 for leavers versus 7.58 for non-leavers. The combined long-day and frequent-travel group shows elevated attrition.
- **Department priorities:** HR has a 30.2% rate (57/189), whereas R&D has the largest number of exits (453). Both rate and volume matter when prioritizing interventions.
- **Employee experience:** low satisfaction in both job and workplace environment is associated with a 38.0% exit rate.

Cohorts may overlap; groups with fewer than 50 profiles are flagged. These descriptive associations are not proof of causality.

## 💡 Retention recommendations

1. Pilot structured onboarding and mentoring for early-tenure employees.
2. Review workload allocation and travel schedules for groups with combined exposure.
3. Investigate work-environment and satisfaction concerns through targeted feedback.
4. Compare hypothetical cost savings with the intervention budget using the What-if report. These scenarios represent assumptions rather than realized financial outcomes.

## 🤖 Predictive analytics

The held-out test set contains 883 profiles and 125 exits. Grouped splitting reduces leakage from repeated profiles, and Random Forest was selected using cross-validation average precision (AP).

| Model | CV AP | Test AP | Test ROC-AUC | Recall (0.50) |
|---|---:|---:|---:|---:|
| Random Forest | 0.329 | 0.375 | 0.714 | 30.4% |
| Logistic Regression | 0.321 | 0.290 | 0.703 | 65.6% |
| HistGradientBoosting | 0.291 | 0.392 | 0.711 | 37.6% |
| Decision Tree | 0.244 | 0.268 | 0.604 | 48.8% |

![Precision–Recall](results/precision_recall.png)

Random Forest has the highest cross-validation AP, while HistGradientBoosting achieves the highest held-out AP. Logistic Regression offers higher recall at the stated threshold. The models show limited predictive signal and are intended for retrospective research, not individual employment decisions.

## 🗂️ Repository structure

| Directory | Contents |
|---|---|
| [data/](data/) | Source datasets and dictionary |
| [sql/](sql/) | Integration view and analytical queries |
| [src/](src/) | Python analysis and Power BI source scripts |
| [results/](results/) | Analytical CSVs, audit and ML metrics |
| [power-bi/](power-bi/) | Final PBIX and PDF |
| [screenshots/](screenshots/) | Six dashboard screenshots |

## ⚙️ Reproduction

Open the PBIX in Power BI Desktop. Extract the two compressed attendance files before running the analysis.

```bash
pip install -r requirements.txt
python src/analyze.py --server "<SQL Server instance>"
python src/business.py --verify-raw
```

SQL Server requires ODBC Driver 18 and appropriate Windows Authentication. A Pandas-only alternative is available with `python src/analyze.py --local`. Power BI build scripts require the original PBIP project structure.

## 📝 Conclusion

This project translates integrated HR data into actionable retention priorities through business analysis and interactive reporting. What-if analysis and ML supplement the findings without replacing real-world validation or management judgment.
