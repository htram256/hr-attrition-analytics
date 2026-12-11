# HR Analytics — Employee Attrition & Retention

**English** | [Tiếng Việt](README.vi.md)

![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=flat-square) ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square) ![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat-square) ![Machine Learning](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square)

## Table of contents
- [1. Project overview](#1-project-overview)
- [2. Business problem](#2-business-problem)
- [3. Tools and data](#3-tools-and-data)
- [4. Data preparation](#4-data-preparation)
- [5. Dashboard and business insights](#5-dashboard-and-business-insights)
- [6. Predictive analytics](#6-predictive-analytics)
- [7. Repository and reproduction](#7-repository-and-reproduction)
- [8. Conclusion](#8-conclusion)

---

## 1. Project overview

An end-to-end HR analytics case study integrating employee, survey and attendance records to understand attrition and identify retention priorities. SQL Server and Python support the analysis; Power BI presents the findings and explores retention scenarios.

| Employee profiles | Recorded exits | Attrition rate | No recorded exit |
| :---: | :---: | :---: | :---: |
| **4,410** | **711** | **16.12%** | **3,699** |

**Report:** [Power BI (.pbix)](power-bi/HR_final.pbix) · [PDF](power-bi/HR_final.pdf)

![Workforce overview](screenshots/01-workforce-overview.png)

## 2. Business problem

Employee turnover can disrupt operations and create recruitment and training costs. The case study focuses on three management questions:

- Which workforce characteristics and working conditions are associated with attrition?
- Which employee segments deserve priority when considering both exit rates and exit counts?
- How can retention initiatives and hypothetical costs be evaluated, with predictive modelling as supporting evidence?

## 3. Tools and data

| Tool | Application |
| --- | --- |
| SQL Server | Integration view, joins and analytical queries |
| Python / Pandas | Cleaning, validation, exploratory analysis and result exports |
| Power BI / DAX | KPI reporting, segmentation, interactive filters and what-if scenarios |
| scikit-learn | Classification, grouped validation and model comparison |

### Dataset

| Source | Content |
| --- | --- |
| general_data.csv | Employee demographics, job attributes and attrition label |
| employee_survey_data.csv | Job and environment satisfaction, work-life balance |
| manager_survey_data.csv | Job involvement and performance |
| in_time.csv.gz / out_time.csv.gz | Attendance timestamps across 261 dates in 2015 |
| data_dictionary.xlsx | Variable definitions |

Original inputs: [data](data/).

## 4. Data preparation

1. Inspect missing values, employee identifiers and source consistency.
2. Convert attendance records into paired daily working durations; retain **1,041,930 valid clock-in/out pairs**.
3. Integrate records by EmployeeID through SQL Server's dbo.EmployeeAnalysis view and validate the output against Pandas.
4. Calculate attrition rates, investigate overlapping segments and prepare analytical outputs and Power BI measures.

See [SQL queries](sql/), [Python scripts](src/) and [data audit](results/data_audit.json).

## 5. Dashboard and business insights

The report includes six pages, progressing from workforce composition to retention actions and predictive evaluation.

### 5.1 Workforce Overview

The HR department has the highest observed attrition rate, **30.2% (57/189)**, while R&D records the largest number of exits (**453**). Prioritisation therefore needs both rate and volume, rather than rate alone. The overview is displayed in Section 1.

### 5.2 Attrition Drivers

![Attrition drivers](screenshots/02-attrition-drivers.png)

- Employees with recorded exits average **8.32 working hours/day**, compared with **7.58** among those without recorded exits.
- Employees with 0–1 years of tenure have a **34.9%** attrition rate (225/645), approximately 18.8 percentage points above the overall rate.

### 5.3 Employee Experience

![Employee experience](screenshots/03-employee-experience.png)

Low satisfaction with both the job and work environment is associated with a **38.0%** attrition rate (60/158). Targeted feedback can help clarify the underlying workplace concerns.

### 5.4 Employee Segmentation

![Employee segmentation](screenshots/04-employee-segmentation.png)

| Segment | Exits / profiles | Attrition rate |
| --- | ---: | ---: |
| Long working days + frequent travel | 69/160 | **43.1%** |
| Early tenure + long working days | 60/129 | **46.5%** |
| Early tenure + poor work-life balance | 21/42 | 50.0% (small cohort) |
| Frequent travel + long commute | 18/111 | 16.2% |

Combined characteristics reveal important differences, but not every combination increases the rate. Cohorts may overlap; groups below 50 profiles are flagged.

### 5.5 Retention Strategy & What-if Analysis

![Retention strategy](screenshots/05-retention-strategy.png)

| Evidence | Proposed intervention |
| --- | --- |
| Elevated attrition in early tenure | Pilot structured onboarding and mentoring |
| Long days combined with frequent travel | Review workload allocation and travel schedules |
| Low job and environment satisfaction | Investigate pain points through targeted feedback |

The what-if analysis compares hypothetical exit reductions, cost per exit and intervention budgets. Estimated savings are scenarios, not realised financial outcomes.

## 6. Predictive analytics

![Predictive analytics](screenshots/06-predictive-analytics.png)

The held-out test set includes **883 profiles and 125 exits**. Grouped splitting reduces leakage from repeated profiles. Average precision (AP) is prioritised because attrition is the minority class.

| Model | CV AP | Test AP | Test ROC-AUC | Recall (0.50) |
| --- | ---: | ---: | ---: | ---: |
| Random Forest | **0.329** | 0.375 | **0.714** | 30.4% |
| Logistic Regression | 0.321 | 0.290 | 0.703 | **65.6%** |
| HistGradientBoosting | 0.291 | **0.392** | 0.711 | 37.6% |
| Decision Tree | 0.244 | 0.268 | 0.604 | 48.8% |

![Precision-recall comparison](results/precision_recall.png)

Random Forest is selected by cross-validation AP; HistGradientBoosting performs best on held-out AP, and Logistic Regression provides greater recall at the stated threshold. These moderate results support exploratory analysis, not individual employment decisions.

## 7. Repository and reproduction

| Folder | Contents |
| --- | --- |
| [data/](data/) | Input datasets and dictionary |
| [sql/](sql/) | Integration and analytical queries |
| [src/](src/) | Python integration, analysis and Power BI scripts |
| [results/](results/) | Audit, analytical outputs and model evaluation |
| [power-bi/](power-bi/) | Final PBIX and PDF |
| [screenshots/](screenshots/) | Six report screenshots |

Open the PBIX in Power BI Desktop. Extract the two compressed attendance files to their original CSV names before running the scripts.

```bash
pip install -r requirements.txt
python src/analyze.py --server "<SQL Server instance>"
python src/business.py --verify-raw
```

SQL Server requires ODBC Driver 18 and appropriate Windows Authentication. A Pandas-only option is available with `python src/analyze.py --local`. Power BI build scripts require the original PBIP structure.

## 8. Conclusion

The analysis identifies early tenure, combined workload and travel, and employee experience as priorities for further HR investigation. It connects integrated data to practical retention proposals while acknowledging that retrospective associations do not establish causality. Retention scenarios and predictive results require real-world validation before implementation.


### Currency presentation (VND)

The updated PBIX, PDF and screenshots present monetary values in VND using a fixed illustrative conversion of **1 INR = 300 VND**. Original source amounts and model inputs remain unchanged. Average monthly income is approximately **VND 19.51 million**.

The default what-if scenario assumes a 10% relative exit reduction, VND 30 million per exit and a VND 900 million programme budget: 71.1 expected avoided exits, VND 2.133 billion gross avoided cost and VND 1.233 billion net scenario value. These are hypothetical planning values, not realised savings. The published SQL/Python scripts and result exports are the earlier INR-based reference version pending source synchronisation.
