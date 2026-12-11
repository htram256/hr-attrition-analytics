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
- [7. Repository structure](#7-repository-structure)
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

In this fictional case study, company XYZ has **4,410 employee profiles**, including **711 recorded exits (16.12%)**. Employee turnover can disrupt workforce stability and operations, while increasing recruitment and training costs.

The analysis addresses four business questions:

- Which factors are associated with employee attrition?
- Which employee segments should be prioritized based on both exit rates and exit counts?
- Which retention initiatives should management test?
- What potential financial value could a reduction in attrition generate?

**Objective:** Translate HR data into actionable business insights, identify priority segments, propose retention strategies and evaluate intervention scenarios.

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

The six-page report follows **Data → Insight → Business Impact → Action**, combining descriptive evidence with targeted retention proposals and predictive evaluation.

### 5.1 Workforce Overview — Rate versus scale

- **HR:** 30.2% attrition (57/189), nearly twice the overall rate of 16.12%.
- **R&D:** 453 exits out of 2,883 profiles (15.7%), accounting for 63.7% of all recorded exits.
- Average monthly income is approximately **VND 19.51 million**.

**Business implication:** HR warrants targeted investigation because of its elevated rate, while R&D warrants attention because of its larger operational exposure. A high rate alone is not sufficient to allocate retention resources. See the overview in Section 1.

### 5.2 Attrition Drivers — Early tenure, workload and career progression

![Attrition drivers](screenshots/02-attrition-drivers.png)

**Early-tenure attrition.** Employees with 0–1 years of tenure recorded **34.9% attrition (225/645)**, 2.17 times the overall rate and 31.6% of all recorded exits. This highlights onboarding and early role adjustment as priorities for investigation.

**Workload and travel pressure.** Employees with recorded exits averaged **8.32 recorded hours/day**, compared with 7.58 among those without recorded exits. Frequent travellers with a 0–4 km commute recorded **33.7% attrition (102/303)**, suggesting commute distance alone is insufficient to explain the pattern. Review rosters, rest periods and travel demands together.

**Compensation and career growth.** At Job Level 2, employees earning VND 30 million or more with zero years since last promotion recorded **31.4% attrition (33/105)**. High pay and recent promotion do not necessarily coincide with lower attrition; investigate role expectations and development opportunities rather than assuming salary alone is the solution.

### 5.3 Employee Experience — The engagement paradox

![Employee experience](screenshots/03-employee-experience.png)

- Low job and environment satisfaction: **38.0% attrition (60/158)**, +21.9 percentage points above the company rate.
- High job involvement combined with low job satisfaction: **22.4% (116/517)**, +6.3 percentage points.

**Business implication:** Involvement does not necessarily imply satisfaction or long-term commitment. Targeted listening sessions and manager check-ins can help identify specific workplace concerns before designing interventions.

### 5.4 Employee Segmentation — Prioritise combinations, not isolated factors

![Employee segmentation](screenshots/04-employee-segmentation.png)

| Segment | Exits / profiles | Attrition rate | Gap vs overall |
| --- | ---: | ---: | ---: |
| Early tenure | 225/645 | **34.9%** | +18.8 pp |
| Long working days + frequent travel | 69/160 | **43.1%** | +27.0 pp |
| Early tenure + 9+ recorded hours/day | 60/129 | **46.5%** | +30.4 pp |
| Early tenure + poor work-life balance | 21/42 | 50.0% (small cohort) | +33.9 pp |
| Frequent travel + long commute | 18/111 | 16.2% | +0.1 pp |

**Business implication:** Not all combinations show elevated attrition; frequent travel combined with long commuting is close to the overall rate. Prioritise the groups with both meaningful exit counts and elevated rates, especially early tenure and workload-related combinations. Cohorts overlap and small samples require caution. Associations are not evidence of causality.

### 5.5 Retention Strategy & What-if Analysis — From insight to action

![Retention strategy](screenshots/05-retention-strategy.png)

| Priority | Evidence | Proposed pilot | Monitoring KPI |
| --- | --- | --- | --- |
| P1 | Early tenure: 34.9% | Buddy programme and structured 30/60/90-day check-ins | Early-tenure exits, check-in completion |
| P1 | Long days + frequent travel: 43.1% | Review rosters, travel schedules and rest periods | Recorded long days, exits among eligible staff |
| P2 | Low job + environment satisfaction: 38.0% | Targeted listening sessions and follow-up actions | Job and environment satisfaction |
| P2 | High-income Job Level 2 cohort: 31.4% | Review career pathways and role expectations | Attrition by job level, career check-in completion |

**Financial impact — illustrative default scenario**

| KPI | Scenario |
| --- | ---: |
| Observed attrition rate | 16.12% |
| Relative reduction assumption | 10% |
| Simulated attrition rate | 14.51% |
| Expected exits avoided | 71.1 |
| Cost per exit | VND 30 million |
| Programme budget | VND 900 million |
| Gross avoided cost | VND 2.133 billion |
| Net scenario value | **VND 1.233 billion** |

This is a planning model, not realised savings. A measured pilot is required to establish actual intervention effects and costs.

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

## 7. Repository structure

| Folder | Contents |
| --- | --- |
| [data/](data/) | Input datasets and dictionary |
| [sql/](sql/) | Integration and analytical queries |
| [src/](src/) | Python integration, analysis and Power BI scripts |
| [results/](results/) | Audit, analytical outputs and model evaluation |
| [power-bi/](power-bi/) | Final PBIX and PDF |
| [screenshots/](screenshots/) | Six report screenshots |

The report was developed in Power BI Desktop, using SQL Server and Python for data integration, processing and analysis.

## 8. Conclusion

The analysis identifies early tenure, combined workload and travel, and employee experience as priorities for further HR investigation. It connects integrated data to practical retention proposals while acknowledging that retrospective associations do not establish causality. Retention scenarios and predictive results require real-world validation before implementation.
