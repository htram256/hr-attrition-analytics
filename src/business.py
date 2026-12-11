"""Check the SQL snapshot against the original files and quantify business cohorts."""
import argparse
import json

import pandas as pd

from analyze import bands, summarize
from integrate import DATA, RESULTS, checksum, integrate_local, read_sources

COHORTS = {
    "All early-tenure profiles": {"tenure": "0–1"},
    "Early tenure + poor balance": {"tenure": "0–1", "balance": "1 · Poor"},
    "Early tenure + long days": {"tenure": "0–1", "hours": "9+ h"},
    "Long days + frequent travel": {"hours": "9+ h", "travel": "Frequent travel"},
    "Frequent travel + long commute": {"travel": "Frequent travel", "commute": "20+ km"},
    "Early tenure + entry level": {"tenure": "0–1", "level": 1},
    "Low job + low environment satisfaction": {"job_sat": "1 · Low", "env_sat": "1 · Low"},
    "HR + early tenure": {"department": "Human Resources", "tenure": "0–1"},
    "R&D + early tenure": {"department": "Research & Development", "tenure": "0–1"},
}
MIN_SAMPLE = 50
# Fixed reporting assumption. MonthlyIncome stays in INR in the source snapshot and ML.
VND_PER_INR = 300
PAY_BAND_EDGES_VND = [0, 35000 * VND_PER_INR, 65000 * VND_PER_INR,
                      100000 * VND_PER_INR, float("inf")]
PAY_BAND_LABELS_VND = ["<10.5m VND", "10.5–<19.5m VND", "19.5–<30m VND", "30m+ VND"]
FAMILIES = {
    "Age × job role": ("age", "role"),
    "Commute × travel": ("commute", "travel"),
    "Tenure × recorded hours": ("tenure", "hours"),
    "Pay × job level × promotion history": ("pay", "level", "promotion"),
    "Hike × training": ("hike", "training"),
    "Job × environment satisfaction": ("job_sat", "env_sat"),
    "Involvement × job satisfaction": ("involvement", "job_sat"),
}


def band(values, edges, labels):
    return pd.cut(values, edges, labels=labels, right=False).astype("string").fillna("Missing")


def business_fields(frame):
    fields = pd.DataFrame(index=frame.index)
    direct = {
        "department": "Department", "role": "JobRole", "age": "AgeBand", "gender": "Gender",
        "tenure": "TenureBand", "hours": "RecordedHoursBand", "level": "JobLevel",
        "monthly_income": "MonthlyIncome", "tenure_years": "YearsAtCompany",
        "recorded_hours": "AvgRecordedHours", "leaver": "Leaver", "rating": "PerformanceRating",
    }
    for field, source in direct.items():
        fields[field] = frame[source]
    fields["monthly_income"] *= VND_PER_INR
    fields["hours"] = fields.hours.replace("Thiếu dữ liệu", "Missing")
    fields["travel"] = frame.BusinessTravel.map({
        "Travel_Frequently": "Frequent travel", "Travel_Rarely": "Occasional travel",
        "Non-Travel": "No travel",
    }).fillna("Missing")
    groups = {
        "commute": ("DistanceFromHome", [0, 5, 10, 20, float("inf")], ["0–4 km", "5–9 km", "10–19 km", "20+ km"]),
        "pay": ("monthly_income", PAY_BAND_EDGES_VND, PAY_BAND_LABELS_VND),
        "hike": ("PercentSalaryHike", [0, 15, 20, float("inf")], ["<15%", "15–19%", "20%+"]),
        "promotion": ("YearsSinceLastPromotion", [0, 1, 3, 6, float("inf")], ["0 years", "1–2 years", "3–5 years", "6+ years"]),
        "training": ("TrainingTimesLastYear", [0, 1, 3, 5, float("inf")], ["0", "1–2", "3–4", "5+"]),
        "manager": ("YearsWithCurrManager", [0, 1, 3, 6, float("inf")], ["0 years", "1–2 years", "3–5 years", "6+ years"]),
    }
    for name, (source, edges, labels) in groups.items():
        fields[name] = band(fields.monthly_income if name == "pay" else frame[source], edges, labels)
    scale = {1: "1 · Low", 2: "2 · Medium", 3: "3 · High", 4: "4 · Very high"}
    for key, col in {"job_sat": "JobSatisfaction", "env_sat": "EnvironmentSatisfaction",
                     "involvement": "JobInvolvement"}.items():
        fields[key] = frame[col].map(scale).fillna("Missing")
    fields["balance"] = frame.WorkLifeBalance.map(
        {1: "1 · Poor", 2: "2 · Fair", 3: "3 · Good", 4: "4 · Best"}).fillna("Missing")
    return fields


def cross_tabs(frame):
    baseline = frame.leaver.mean()
    cells = []
    for family, fields in FAMILIES.items():
        groups = frame.groupby(list(fields), observed=True, dropna=False).leaver.agg(
            Employees="size", Leavers="sum").reset_index()
        groups["Family"] = family
        groups["Definition"] = groups[list(fields)].astype(str).agg(" | ".join, axis=1)
        groups["Rate"] = groups.Leavers / groups.Employees
        groups["GapPP"] = 100 * (groups.Rate - baseline)
        groups["AboveBenchmarkExits"] = groups.Leavers - groups.Employees * baseline
        groups["SmallSample"] = groups.Employees < MIN_SAMPLE
        cells.append(groups)
    return pd.concat(cells, ignore_index=True)


def cohort_definitions(frame):
    definitions = COHORTS.copy()
    cells = cross_tabs(frame)
    for family, fields in FAMILIES.items():
        eligible = cells.loc[cells.Family.eq(family) & ~cells.SmallSample &
                             cells.GapPP.gt(0) & ~cells.Definition.str.contains("Missing")]
        if eligible.empty:
            continue
        row = eligible.sort_values(
            ["AboveBenchmarkExits", "Employees", "Definition"],
            ascending=[False, False, True],
        ).iloc[0]
        settings = {}
        for field in fields:
            settings[field] = int(row[field]) if field == "level" else str(row[field])
        definitions[f"{family}: {row.Definition}"] = settings
    return definitions


def evidence(frame):
    records = []
    baseline = frame.leaver.mean()
    for name, filters in cohort_definitions(frame).items():
        mask = frame[list(filters)].eq(pd.Series(filters)).all(axis=1)
        cohort = frame.loc[mask, "leaver"]
        other = frame.loc[~mask, "leaver"]
        records.append(dict(Cohort=name, Employees=len(cohort), Leavers=int(cohort.sum()),
                            Rate=cohort.mean(), OtherRate=other.mean(),
                            Gap=cohort.mean()-other.mean(), CompanyRate=baseline,
                            CompanyGapPP=100*(cohort.mean()-baseline),
                            AboveBenchmarkExits=cohort.sum()-len(cohort)*baseline,
                            SmallSample=len(cohort) < MIN_SAMPLE))
    return pd.DataFrame(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-raw", action="store_true")
    args = parser.parse_args()
    snapshot = pd.read_csv(RESULTS / "employee_analysis.csv")
    audit = json.loads((RESULTS / "data_audit.json").read_text(encoding="utf-8"))
    assert not snapshot.EmployeeID.duplicated().any()
    assert snapshot.Leaver.eq(snapshot.Attrition.eq("Yes")).all()
    assert audit["sha256"] == {name: checksum(DATA / name) for name in audit["sha256"]}
    if args.verify_raw:
        original, _ = read_sources()
        pd.testing.assert_frame_equal(snapshot, bands(integrate_local(original)), check_dtype=False)
    frame = business_fields(snapshot)
    cross_tabs(frame).to_csv(RESULTS / "multidimensional_evidence.csv", index=False)
    selected = evidence(frame)
    selected.to_csv(RESULTS / "priority_cohorts.csv", index=False)
    pairs = [("hours", "travel"), ("pay", "level"), ("manager", "tenure"),
             ("job_sat", "env_sat"), ("department", "tenure")]
    data = frame.rename(columns={"leaver": "Leaver"})
    combinations = []
    for first, second in pairs:
        part = summarize(data, [first, second]).rename(columns={first: "GroupA", second: "GroupB"})
        combinations.append(part.assign(DimensionA=first, DimensionB=second))
    pd.concat(combinations, ignore_index=True).to_csv(RESULTS / "business_cross_tabs.csv", index=False)
    print(f"Verified {len(frame)} workforce rows, {frame.leaver.sum()} leavers, {len(selected)} candidate cohorts.")
