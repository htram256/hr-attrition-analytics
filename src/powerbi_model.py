"""Build the Power BI model from verified, portable Import snapshots."""
import base64
import json
import zlib

import pandas as pd

from business import MIN_SAMPLE, PAY_BAND_LABELS_VND, VND_PER_INR, business_fields, cohort_definitions
from integrate import RESULTS, ROOT

MODEL = ROOT / "HR.SemanticModel" / "definition"
HR, ML, ROC, IMPACT, COHORT = "Workforce", "Models", "ROC", "Feature Impact", "Cohorts"
REDUCTION, COST, BUDGET = "Relative Reduction", "Replacement Cost", "Program Budget"
ACTIONS = "Retention Actions"
FIELDS = {
    "department": "Department", "role": "Job Role", "age": "Age Band", "gender": "Gender",
    "tenure": "Tenure Band", "hours": "Working Hours Band", "level": "Job Level",
    "monthly_income": "Income VND", "tenure_years": "Tenure Years",
    "recorded_hours": "Hours Recorded", "leaver": "Attrition Flag", "rating": "Performance Rating",
    "travel": "Business Travel", "commute": "Distance Band", "pay": "Income Band",
    "hike": "Salary Hike Band", "promotion": "Years Since Promotion", "training": "Training Frequency",
    "manager": "Years with Manager", "job_sat": "Job Satisfaction", "env_sat": "Environment Satisfaction",
    "involvement": "Job Involvement", "balance": "Work-Life Balance",
}
ORDERS = {
    "tenure": ["0–1", "2–4", "5–9", "10+"],
    "hours": ["<7 h", "7–<8 h", "8–<9 h", "9+ h", "Missing"],
    "commute": ["0–4 km", "5–9 km", "10–19 km", "20+ km", "Missing"],
    "pay": [*PAY_BAND_LABELS_VND, "Missing"],
    "hike": ["<15%", "15–19%", "20%+", "Missing"],
}
RAW = ("Income VND", "Tenure Years", "Hours Recorded", "Attrition Flag")
MEASURES = {
    "Total Employees": ("COUNTROWS(Workforce)", "#,0"),
    "Attrition Count": ("SUM(Workforce[Attrition Flag])", "#,0"),
    "Attrition Rate": ("DIVIDE([Attrition Count], [Total Employees])", "0.00%"),
    "Retained Employees": ("[Total Employees] - [Attrition Count]", "#,0"),
    "Average Tenure": ("AVERAGE(Workforce[Tenure Years])", '0.0 "years"'),
    "Average Monthly Income": ("AVERAGE(Workforce[Income VND])", '"VND " #,0'),
    "Average Recorded Hours": ("AVERAGE(Workforce[Hours Recorded])", '0.00 "h"'),
    "Company Attrition Rate": ("CALCULATE([Attrition Rate], REMOVEFILTERS(Workforce))", "0.00%"),
    "Gap vs Company": ("100 * ([Attrition Rate] - [Company Attrition Rate])", '+0.0" pp";-0.0" pp";0.0" pp"'),
    "Scope": ('IF(ISFILTERED(Workforce[Department]), SELECTEDVALUE(Workforce[Department], "Selected departments"), "All departments")', None),
    "Scope Summary": ('IF([Total Employees] > 0, "Current selection · " & FORMAT([Attrition Rate], "0.00%") & " · " & FORMAT([Attrition Count], "#,0") & " exits / " & FORMAT([Total Employees], "#,0") & " profiles · " & FORMAT([Gap vs Company], "+0.0;-0.0;0.0") & " pp vs company", "Current selection · No matching profiles")', None),
    "Cell Evidence": (f'IF([Total Employees] > 0, FORMAT([Attrition Rate], "0.0%") & " · " & FORMAT([Attrition Count], "#,0") & "/" & FORMAT([Total Employees], "#,0") & " · " & FORMAT([Gap vs Company], "+0.0;-0.0;0.0") & "pp" & IF([Total Employees] < {MIN_SAMPLE}, " *", ""))', None),
    "Cell Background": (f'IF([Total Employees] > 0, SWITCH(TRUE(), [Total Employees] < {MIN_SAMPLE}, "#F2F4F7", [Gap vs Company] >= 10, "#F7DBCA", [Gap vs Company] >= 5, "#FBEDE4", [Gap vs Company] <= -5, "#DFEEF8", "#FFFFFF"))', None),
    "Department Rate Title": ('"Attrition by department · " & [Scope]', None),
    "Role Rate Title": ('"Attrition by job role · " & [Scope]', None),
    "Cohort Title": ('"Priority cohorts · " & [Scope]', None),
    "Scenario Title": ('"Observed baseline · " & [Scope]', None),
    "Scenario Reduction": ("SELECTEDVALUE('Relative Reduction'[Reduction], 0.10)", "0%"),
    "Scenario Replacement": (f"SELECTEDVALUE('Replacement Cost'[Cost per Exit], {100000 * VND_PER_INR})", '"VND " #,0'),
    "Scenario Budget": (f"SELECTEDVALUE('Program Budget'[Budget], {3000000 * VND_PER_INR})", '"VND " #,0'),
    "Simulated Attrition Rate": ("[Attrition Rate] * (1 - [Scenario Reduction])", "0.00%"),
    "Expected Exits Avoided": ("[Attrition Count] * [Scenario Reduction]", "0.0"),
    "Gross Avoided Cost": ("[Expected Exits Avoided] * [Scenario Replacement]", '"VND " #,0'),
    "Net Scenario Value": ("IF([Total Employees] > 0, [Gross Avoided Cost] - [Scenario Budget])", '"VND " #,0;-"VND " #,0'),
    "Gross Value VND Millions": ('DIVIDE([Gross Avoided Cost], 1000000)', '0.00"m"'),
    "Net Value VND Millions": ('DIVIDE([Net Scenario Value], 1000000)', '0.00"m"'),
}


def write_table(name, frame, measures=None, hidden=(), ordering=None, formats=None):
    measures = measures or {}
    ordering = ordering or {}
    formats = formats or {}
    names = [field.casefold() for field in [*frame.columns, *measures]]
    if len(names) != len(set(names)):
        raise ValueError(f"Duplicate fields in {name}")
    kinds = {"text": ("string", "type text"), "int": ("int64", "Int64.Type"),
             "float": ("double", "type number")}
    columns, conversions = [], []
    for field, dtype in frame.dtypes.items():
        kind = "int" if pd.api.types.is_integer_dtype(dtype) else (
            "float" if pd.api.types.is_float_dtype(dtype) else "text")
        tmdl, m = kinds[kind]
        lines = [f"\tcolumn '{field}'", f"\t\tdataType: {tmdl}"]
        if field in hidden:
            lines.append("\t\tisHidden")
        if field in ordering:
            lines.append(f"\t\tsortByColumn: '{ordering[field]}'")
        if name == REDUCTION or (name == ROC and field == "False Positive Rate"):
            lines.append("\t\tformatString: 0.0%")
        if name in (COST, BUDGET):
            lines.append('\t\tformatString: "VND " #,0')
        if field in formats:
            lines.append(f"\t\tformatString: {formats[field]}")
        lines += ["\t\tsummarizeBy: none", f"\t\tsourceColumn: {field}"]
        columns.append("\n".join(lines))
        conversions.append("{" + json.dumps(field) + ", " + m + "}")
    dax = [f"\tmeasure '{key}' = {expr}" + (f"\n\t\tformatString: {fmt}" if fmt else "")
           for key, (expr, fmt) in measures.items()]
    raw = frame.to_json(orient="values", double_precision=14, force_ascii=False).encode()
    compressor = zlib.compressobj(level=9, wbits=-15)
    payload = base64.b64encode(compressor.compress(raw) + compressor.flush()).decode()
    field_names = ", ".join(json.dumps(field) for field in frame.columns)
    partition = (
        f"\tpartition '{name}' = m\n\t\tmode: import\n\t\tsource =\n"
        "\t\t\t\tlet\n"
        f'\t\t\t\t    Rows = Json.Document(Binary.Decompress(Binary.FromText("{payload}", '
        "BinaryEncoding.Base64), Compression.Deflate)),\n"
        f"\t\t\t\t    Snapshot = Table.FromRows(Rows, {{{field_names}}}),\n"
        f"\t\t\t\t    Typed = Table.TransformColumnTypes(Snapshot, {{{', '.join(conversions)}}})\n"
        "\t\t\t\tin\n\t\t\t\t    Typed"
    )
    path = MODEL / "tables" / f"{name}.tmdl"
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n\n".join([f"table '{name}'", *dax, *columns, partition]) + "\n", encoding="utf-8")


def workforce():
    frame = business_fields(pd.read_csv(RESULTS / "employee_analysis.csv")).rename(columns=FIELDS)
    ordering = {}
    for short, values in ORDERS.items():
        field = FIELDS[short]
        rank = field + " Order"
        frame[rank] = frame[field].map({value: index for index, value in enumerate(values)}).fillna(len(values)).astype(int)
        ordering[field] = rank
    write_table(HR, frame, MEASURES, hidden=(*RAW, *ordering.values()), ordering=ordering,
                formats={FIELDS["monthly_income"]: '"VND " #,0'})


def model_results():
    frame = pd.read_csv(RESULTS / "model_metrics.csv").merge(
        pd.read_csv(RESULTS / "test_pr_auc.csv"), on="Model", validate="one_to_one"
    ).merge(pd.read_csv(RESULTS / "confusion_matrix.csv"), on="Model", validate="one_to_one")
    fields = ["CV_AP", "Test_AP", "Test_PR_AUC", "Test_ROC_AUC", "Precision", "Recall", "F1",
              "TP", "FP", "FN", "TN"]
    renamed = {source: source + "_value" for source in fields}
    frame = frame[["Model", *fields]].rename(columns=renamed)
    formats = {target: "#,0" if source in ("TP", "FP", "FN", "TN") else "0.000"
               for source, target in renamed.items()}
    write_table(ML, frame, formats=formats)
    points = pd.read_csv(RESULTS / "roc_points.csv").rename(columns={"FPR": "False Positive Rate", "TPR": "TruePositive"})
    # Keep the upper end of each vertical ROC step for the native line visual.
    points = points.groupby(["Model", "False Positive Rate"], as_index=False).TruePositive.max()
    write_table(ROC, points, {"True Positive Rate": ("MAX(ROC[TruePositive])", "0.0%")},
                hidden=("TruePositive",))
    impact = pd.read_csv(RESULTS / "permutation_importance.csv").head(8)
    labels = {"YearsAtCompany": "Years at company", "TotalWorkingYears": "Total working years",
              "BusinessTravel": "Business travel", "YearsWithCurrManager": "Years with manager",
              "JobRole": "Job role", "DistanceFromHome": "Distance from home", "JobLevel": "Job level",
              "YearsSinceLastPromotion": "Years since promotion", "MonthlyIncome": "Monthly income",
              "NumCompaniesWorked": "Prior employers", "StockOptionLevel": "Stock option level",
              "Department": "Department"}
    impact = impact[["Feature", "APDrop"]].assign(Feature=lambda table: table.Feature.replace(labels))
    write_table(IMPACT, impact, {"AP decrease": ("MAX('Feature Impact'[APDrop])", "0.000")}, hidden=("APDrop",))


def cohort_table(definitions):
    expressions = {}
    for source in ("Total Employees", "Attrition Count"):
        cases = []
        for label, inputs in definitions.items():
            clauses = []
            for key, value in inputs.items():
                literal = json.dumps(value, ensure_ascii=False) if isinstance(value, str) else str(value)
                clauses.append(f"KEEPFILTERS(Workforce[{FIELDS[key]}] = {literal})")
            cases.append(f'"{label}", CALCULATE([{source}], {", ".join(clauses)})')
        expressions["Cohort " + source] = ("SWITCH(SELECTEDVALUE(Cohorts[Cohort]), " + ", ".join(cases) + ")", "#,0")
    expressions.update({
        "Cohort Attrition Rate": ("DIVIDE([Cohort Attrition Count], [Cohort Total Employees])", "0.0%"),
        "Cohort Gap": ("IF([Cohort Total Employees] > 0, 100 * ([Cohort Attrition Rate] - [Company Attrition Rate]))",
                       '+0.0" pp";-0.0" pp";0.0" pp"'),
        "Cohort Evidence": ('IF([Cohort Total Employees] > 0, IF([Cohort Total Employees] < 50, "Small sample", "Review"))', None),
        "Cohort Observed Excess": ("IF([Cohort Total Employees] > 0, [Cohort Attrition Count] - [Cohort Total Employees] * [Company Attrition Rate])", "0.0"),
    })
    rationale = {
        "Early tenure + poor balance": "Validate onboarding schedules",
        "Early tenure + long days": "Audit new-hire shift spans",
        "Long days + frequent travel": "Pilot travel rotation",
        "Frequent travel + long commute": "Weak full-sample signal",
        "Early tenure + entry level": "Review role expectations",
        "Low job + low environment satisfaction": "Run listening sessions",
        "HR + early tenure": "Validate in later hire cohorts",
        "R&D + early tenure": "Prioritize by exit volume",
    }
    write_table(COHORT, pd.DataFrame({"Cohort": list(definitions),
                                     "Research Follow-up": [rationale.get(label, "Compare within the same job context")
                                                            for label in definitions]}),
                expressions)


def action_table(definitions):
    def selected(family):
        return next((name for name in definitions if name.startswith(family + ": ")), None)

    rows = [
        ("All early-tenure profiles", "Early exits during onboarding", "Loss of recent hires and ramp-up capacity",
         "Pilot buddy + 30/60/90-day check-ins in R&D and HR.", "90-day exits / eligible hires; check-in completion"),
        ("Long days + frequent travel", "Long clock spans with frequent travel", "Schedule coverage and continuity at risk",
         "Audit rosters and rest periods; pilot travel rotation.", "Exits / eligible staff; long spans; service levels"),
        ("Low job + low environment satisfaction", "Low ratings in both surveys", "Teams may lose experience and continuity",
         "Run listening sessions; resolve the recurring issues with owners.", "Survey response, action closure and cohort attrition"),
        (selected("Pay × job level × promotion history"), "Pay and career progression", "Potential gaps in internal progression",
         "Review progression and pay within job level before changing policy.", "Promotion eligibility, internal moves and cohort attrition"),
        (selected("Hike × training"), "Training and pay progression", "Potential mismatch between development and recognition",
         "Audit access, role mix and follow-through before expanding training.", "Training access, completion and cohort attrition"),
        ("Frequent travel + long commute", "Travel and long commute", "Potential exposure, with priority dependent on the evidence",
         "Monitor jointly; confirm journey data before funding a commute pilot.", "Exits / eligible staff by travel and distance"),
    ]
    rows = [row for row in rows if row[0] is not None]
    actions = pd.DataFrame(rows, columns=["Cohort Key", "Business Issue", "Business Impact",
                                         "Recommended Action", "Monitoring KPI"])
    measures = {}
    for name, source, fmt in (
        ("Action Profiles", "Cohort Total Employees", "#,0"),
        ("Action Exits", "Cohort Attrition Count", "#,0"),
        ("Action Rate", "Cohort Attrition Rate", "0.0%"),
        ("Action Gap", "Cohort Gap", '0.0" pp"'),
        ("Benchmark Excess", "Cohort Observed Excess", "0.0"),
    ):
        measures[name] = (f"CALCULATE([{source}], TREATAS(VALUES('Retention Actions'[Cohort Key]), Cohorts[Cohort]))", fmt)
    measures.update({
        "Supporting Evidence": ('IF([Action Profiles] > 0, FORMAT([Action Rate],"0.0%") & " · " & FORMAT([Action Exits],"#,0") & "/" & FORMAT([Action Profiles],"#,0") & " · " & FORMAT([Action Gap],"+0.0;-0.0;0.0") & " pp")', None),
        "Priority Level": (f'VAR N = [Action Profiles] VAR Delta = [Action Gap] VAR Excess = [Benchmark Excess] RETURN SWITCH(TRUE(), N <= 0, "Outside selection", N < {MIN_SAMPLE}, "Validate · small N", Delta >= 5 && Excess >= 35, "P1 · pilot", Delta >= 5 && Excess >= 15, "P2 · investigate", "P3 · monitor")', None),
    })
    write_table(ACTIONS, actions, measures, hidden=("Cohort Key",))


def create_model():
    workforce()
    model_results()
    definitions = cohort_definitions(business_fields(pd.read_csv(RESULTS / "employee_analysis.csv")))
    cohort_table(definitions)
    action_table(definitions)
    write_table(REDUCTION, pd.DataFrame({"Reduction": [i / 100 for i in range(0, 31, 5)]}))
    write_table(COST, pd.DataFrame({"Cost per Exit": [amount * VND_PER_INR for amount in range(50000, 250001, 25000)]}))
    write_table(BUDGET, pd.DataFrame({"Budget": [amount * VND_PER_INR for amount in range(0, 10000001, 1000000)]}))
    model_file = MODEL / "model.tmdl"
    lines = model_file.read_text(encoding="utf-8-sig").splitlines()
    base = "\n".join(line for line in lines if not line.startswith("ref table ")).rstrip()
    refs = "\n".join(f"ref table '{name}'" for name in (HR, ML, ROC, IMPACT, COHORT, ACTIONS, REDUCTION, COST, BUDGET))
    model_file.write_text(base + "\n\n" + refs + "\n", encoding="utf-8")
    relationship = "relationship ec9ce5e2-9eb5-4169-a42b-21a61fb84c9f\n\tfromColumn: ROC.Model\n\ttoColumn: Models.Model\n"
    (MODEL / "relationships.tmdl").write_text(relationship, encoding="utf-8")
    for old in ("Nhân sự", "Mô hình", "Tầm quan trọng"):
        (MODEL / "tables" / f"{old}.tmdl").unlink(missing_ok=True)
