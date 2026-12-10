"""Generate descriptive evidence and compare four classifiers on a held-out sample."""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, auc, average_precision_score, balanced_accuracy_score,
                             confusion_matrix, f1_score, precision_score, recall_score,
                             roc_auc_score, roc_curve, precision_recall_curve)
from sklearn.model_selection import StratifiedGroupKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from integrate import DATA, RESULTS, checksum, integrate_local, integrate_sql, read_sources

SEED = 42
SEGMENTS = [
    "Department", "JobRole", "AgeBand", "TenureBand", "BusinessTravel",
    "JobSatisfactionBand", "WorkLifeBalanceBand", "RecordedHoursBand",
    "EnvironmentSatisfaction", "JobInvolvement",
]


def bands(frame):
    result = frame.copy()
    result["Leaver"] = result.Attrition.eq("Yes").astype(int)
    definitions = {
        "AgeBand": ("Age", [0, 25, 35, 45, 55, np.inf],
                    ["18–24", "25–34", "35–44", "45–54", "55+"]),
        "TenureBand": ("YearsAtCompany", [-1, 2, 5, 10, np.inf],
                       ["0–1", "2–4", "5–9", "10+"]),
        "RecordedHoursBand": ("AvgRecordedHours", [0, 7, 8, 9, np.inf],
                              ["<7 h", "7–<8 h", "8–<9 h", "9+ h"]),
    }
    for name, (column, bins, labels) in definitions.items():
        result[name] = pd.cut(result[column], bins=bins, labels=labels, right=False
                              ).astype("string").fillna("Thiếu dữ liệu")
    result["JobSatisfactionBand"] = result.JobSatisfaction.map(
        {1: "1 · Thấp", 2: "2 · Trung bình", 3: "3 · Cao", 4: "4 · Rất cao"}
    ).fillna("Thiếu dữ liệu")
    result["WorkLifeBalanceBand"] = result.WorkLifeBalance.map(
        {1: "1 · Kém", 2: "2 · Khá", 3: "3 · Tốt", 4: "4 · Rất tốt"}
    ).fillna("Thiếu dữ liệu")
    return result


def summarize(frame, dimensions):
    output = frame.groupby(dimensions, dropna=False, observed=True).Leaver.agg(
        Employees="size", Leavers="sum").reset_index()
    n, p = output.Employees, output.Leavers / output.Employees
    z = 1.959964
    midpoint = (p + z*z / (2*n)) / (1 + z*z/n)
    margin = z * np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return output.assign(Rate=p, WilsonLow=(midpoint-margin).clip(0, 1),
                         WilsonHigh=(midpoint+margin).clip(0, 1))


def descriptive(frame):
    summaries = []
    for name in SEGMENTS:
        part = summarize(frame, name).rename(columns={name: "Group"})
        part["Group"] = part.Group.astype("string").fillna("Thiếu dữ liệu")
        summaries.append(part.assign(Dimension=name))
    pd.concat(summaries, ignore_index=True).to_csv(RESULTS / "segments.csv", index=False)
    summarize(frame, ["Department", "TenureBand"]).to_csv(
        RESULTS / "department_tenure.csv", index=False)
    summarize(frame, ["Department", "BusinessTravel"]).to_csv(
        RESULTS / "department_travel.csv", index=False)
    frame.groupby("Attrition").agg(
        Employees=("EmployeeID", "size"), EmployeesWithHours=("AvgRecordedHours", "count"),
        MeanRecordedHours=("AvgRecordedHours", "mean"),
        MedianRecordedDays=("MatchedWorkDays", "median"),
    ).to_csv(RESULTS / "attendance_by_attrition.csv")


def compare_models(frame, curves_only=False):
    # Use a stable, compact set of work-related predictors. Exclude descriptors that
    # are sensitive, lack timing, or can encode departure through attendance coverage.
    selected = ["BusinessTravel", "Department", "DistanceFromHome", "JobLevel",
                "JobRole", "MonthlyIncome", "NumCompaniesWorked", "StockOptionLevel",
                "TotalWorkingYears", "YearsAtCompany", "YearsWithCurrManager",
                "YearsSinceLastPromotion"]
    x, y = frame[selected], frame.Leaver
    # Block repeated employment profiles, including variants in survey responses.
    group_fields = [column for column in selected if column != "NumCompaniesWorked"]
    groups = pd.util.hash_pandas_object(x[group_fields], index=False)
    split = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    train, test = next(split.split(x, y, groups))
    assert not set(groups.iloc[train]) & set(groups.iloc[test])
    x_train, x_test = x.iloc[train], x.iloc[test]
    y_train, y_test = y.iloc[train], y.iloc[test]
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED + 1)
    categorical = x.select_dtypes(include=["object", "string"]).columns
    numeric = x.columns.difference(categorical)
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1500, class_weight="balanced",
                                                  random_state=SEED),
        "Decision Tree": DecisionTreeClassifier(max_depth=6, min_samples_leaf=25,
                                                class_weight="balanced", random_state=SEED),
        "Random Forest": RandomForestClassifier(n_estimators=200, min_samples_leaf=8,
                                                class_weight="balanced", random_state=SEED,
                                                n_jobs=2),
        "HistGradientBoosting": HistGradientBoostingClassifier(max_iter=150, max_leaf_nodes=15,
                                                               class_weight="balanced",
                                                               random_state=SEED),
    }
    rows, matrices, curves, roc_points, areas = [], [], {}, [], []
    for name, estimator in models.items():
        prep = ColumnTransformer([
            ("number", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), numeric),
            ("category", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                        OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
             categorical),
        ])
        pipe = make_pipeline(prep, estimator)
        if not curves_only:
            cv_result = cross_validate(pipe, x_train, y_train, groups=groups.iloc[train],
                                   cv=cv, scoring=["average_precision", "roc_auc"],
                                   error_score="raise")
        pipe.fit(x_train, y_train)
        score = pipe.predict_proba(x_test)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, score)
        precision, recall, _ = precision_recall_curve(y_test, score)
        roc_points.append(pd.DataFrame({"Model": name, "FPR": fpr, "TPR": tpr}))
        areas.append(dict(Model=name, Test_PR_AUC=auc(recall, precision),
                          Test_AP=average_precision_score(y_test, score),
                          Test_ROC_AUC=roc_auc_score(y_test, score)))
        if curves_only:
            continue
        prediction = score >= .5
        rows.append(dict(Model=name, CV_AP=np.mean(cv_result["test_average_precision"]),
                         CV_AP_SD=np.std(cv_result["test_average_precision"], ddof=1),
                         CV_ROC_AUC=np.mean(cv_result["test_roc_auc"]),
                         Test_AP=average_precision_score(y_test, score),
                         Test_ROC_AUC=roc_auc_score(y_test, score),
                         Precision=precision_score(y_test, prediction, zero_division=0),
                         Recall=recall_score(y_test, prediction),
                         F1=f1_score(y_test, prediction),
                         Accuracy=accuracy_score(y_test, prediction),
                         BalancedAccuracy=balanced_accuracy_score(y_test, prediction)))
        tn, fp, fn, tp = confusion_matrix(y_test, prediction, labels=[0, 1]).ravel()
        matrices.append(dict(Model=name, TN=tn, FP=fp, FN=fn, TP=tp))
        curves[name] = precision_recall_curve(y_test, score)
    areas_frame = pd.DataFrame(areas)
    if curves_only:
        existing = pd.read_csv(RESULTS / "model_metrics.csv").set_index("Model").sort_index()
        derived = areas_frame.set_index("Model").sort_index()
        np.testing.assert_allclose(derived[["Test_AP", "Test_ROC_AUC"]],
                                    existing[["Test_AP", "Test_ROC_AUC"]], atol=1e-10, rtol=0)
        previous = json.loads((RESULTS / "model_run.json").read_text(encoding="utf-8"))
        if previous["Test"] != len(test) or previous["TestLeavers"] != int(y_test.sum()):
            raise ValueError("The reconstructed test set differs from the saved evaluation")
    pd.concat(roc_points, ignore_index=True).to_csv(RESULTS / "roc_points.csv", index=False)
    areas_frame[["Model", "Test_PR_AUC"]].to_csv(RESULTS / "test_pr_auc.csv", index=False)
    if curves_only:
        return
    metrics = pd.DataFrame(rows).sort_values("CV_AP", ascending=False)
    metrics.to_csv(RESULTS / "model_metrics.csv", index=False)
    pd.DataFrame(matrices).to_csv(RESULTS / "confusion_matrix.csv", index=False)
    winner = metrics.iloc[0].Model
    selected_pipeline = make_pipeline(prep, models[winner]).fit(x_train, y_train)
    importance = permutation_importance(selected_pipeline, x_test, y_test,
                                       scoring="average_precision", n_repeats=15,
                                       random_state=SEED)
    pd.DataFrame(dict(Feature=selected, APDrop=importance.importances_mean,
                      SD=importance.importances_std)).sort_values("APDrop", ascending=False
                      ).to_csv(RESULTS / "permutation_importance.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    for name, (precision, recall, _) in curves.items():
        ap = metrics.set_index("Model").at[name, "Test_AP"]
        ax.step(recall, precision, where="post", label=f"{name} (AP {ap:.3f})")
    ax.axhline(y_test.mean(), linestyle="--", color="gray", label="Tỷ lệ nghỉ trong tập test")
    ax.set(xlabel="Recall", ylabel="Precision", xlim=(0, 1), ylim=(0, 1.04))
    ax.legend(loc="best")
    fig.savefig(RESULTS / "precision_recall.png", dpi=150)
    plt.close(fig)
    return dict(Train=len(train), Test=len(test), TestLeavers=int(y_test.sum()),
                TestPrevalence=float(y_test.mean()), Threshold=.5, SelectedModel=winner,
                UniqueGroups=groups.nunique(), RepeatedProfiles=int(groups.duplicated(False).sum()),
                Features=selected, Seed=SEED)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", default=os.getenv("HR_SQL_SERVER", "."))
    parser.add_argument("--driver", default=os.getenv("HR_SQL_DRIVER", "ODBC Driver 18 for SQL Server"))
    parser.add_argument("--local", action="store_true", help="Explicit pandas-only reproduction")
    parser.add_argument("--curves-only", action="store_true",
                        help="Rebuild held-out ROC and PR-AUC using the saved SQL snapshot")
    options = parser.parse_args()
    if options.curves_only:
        compare_models(pd.read_csv(RESULTS / "employee_analysis.csv"), curves_only=True)
        print("Held-out ROC and PR-AUC verified against the saved test metrics.")
        return
    RESULTS.mkdir(exist_ok=True)
    before = {path.name: checksum(path) for path in sorted(DATA.iterdir()) if path.is_file()}
    tables, audit = read_sources()
    if options.local:
        integrated = integrate_local(tables)
    else:
        integrated = integrate_sql(tables, options.server, options.driver)
        pd.testing.assert_frame_equal(integrated, integrate_local(tables), check_dtype=False)
    audit["source"] = "pandas" if options.local else "SQL Server dbo.EmployeeAnalysis"
    audit["sha256"] = {path.name: checksum(path) for path in sorted(DATA.iterdir()) if path.is_file()}
    if audit["sha256"] != before:
        raise RuntimeError("Original data changed during analysis")
    audit["constants"] = [col for col in integrated if integrated[col].nunique(dropna=False) == 1]
    frame = bands(integrated)
    descriptive(frame)
    frame.to_csv(RESULTS / "employee_analysis.csv", index=False)
    (RESULTS / "data_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    run = compare_models(frame)
    (RESULTS / "model_run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
    print(f"{audit['source']}: {len(frame)} employees, {frame.Leaver.sum()} leavers")


if __name__ == "__main__":
    main()
