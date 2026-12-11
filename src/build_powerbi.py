"""Generate the English Power BI report in HR.pbip."""
import json
import shutil

import pandas as pd

from business import business_fields, evidence
from finalize_report import finalize
from integrate import RESULTS, ROOT
from powerbi_model import ACTIONS, BUDGET, COHORT, COST, FIELDS, HR, IMPACT, ML, REDUCTION, ROC, create_model

REPORT = ROOT / "HR.Report"
PAGES = REPORT / "definition" / "pages"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
NAVY, BLUE, INK, MUTED, BG, ALERT = "#16487A", "#226AB2", "#153352", "#4D6580", "#EFF6FC", "#BC531D"
WHITE, EDGE, ICE = "#FFFFFF", "#CADFF1", "#E2EFFA"
PAGES_INFO = [
    ("home", "People Analytics", "Home"),
    ("26de98a4ada439d38b24", "Executive Overview", "Overview"),
    ("working_conditions", "Working Conditions & Workload", "Working conditions"),
    ("compensation", "Compensation & Career Growth", "Compensation"),
    ("experience", "Employee Experience", "Experience"),
    ("segmentation", "Employee Segmentation", "Segmentation"),
    ("implications", "Business Implications", "Business implications"),
    ("strategy", "Retention Strategy & What-if Analysis", "Retention strategy"),
    ("models", "Predictive Analytics", "Predictive analytics"),
]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def literal(value):
    if isinstance(value, bool):
        value = str(value).lower()
    elif isinstance(value, (float, int)):
        value = f"{value}D"
    else:
        value = "'" + value.replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": value}}}


def color(hex_code):
    return {"solid": {"color": literal(hex_code)}}


def fmt(**properties):
    return [{"properties": properties}]


def button_style(**properties):
    return [*fmt(show=literal(True)), {"selector": {"id": "default"}, "properties": properties}]


def projection(table, field, kind):
    return {"field": {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": field}},
            "queryRef": f"{table}.{field}", "nativeQueryRef": field}


def column(name, entity=HR):
    return projection(entity, FIELDS.get(name, name) if entity == HR else name, "Column")


def measure(name, entity=HR):
    return projection(entity, name, "Measure")


def model_metric(source, caption):
    return dict(column(source + "_value", ML), displayName=caption)


def model_chart_metric(source, caption):
    # Models has exactly one row per model, so Sum shows its stored test metric.
    metric = model_metric(source, caption)
    metric["field"] = {"Aggregation": {"Expression": metric["field"], "Function": 0}}
    metric["queryRef"] = f"Sum({metric['queryRef']})"
    metric["nativeQueryRef"] = f"Sum of {source}_value"
    return metric


class Page:
    def __init__(self, index, question, slicers=()):
        self.name, title, _ = PAGES_INFO[index]
        self.folder = PAGES / self.name
        self.index = 0
        self.boxes = []
        self.has_matrix = False
        write_json(self.folder / "page.json", {
            "$schema": f"{SCHEMA}/page/2.1.0/schema.json", "name": self.name,
            "displayName": title, "displayOption": "FitToPage", "width": 1600, "height": 900,
            "objects": {"background": fmt(color=color(BG), transparency=literal(0))},
        })
        self.text("rail", "", (0, 0, 208, 900), 10, background="#F8FBFF", layer=True)
        self.text("rail_rule", "", (208, 0, 2, 900), 10, background=EDGE, layer=True)
        self.text("brand_tile", "", (14, 14, 182, 106), 10, background=NAVY, layer=True, radius=16)
        self.text("brand", "People\nAnalytics", (24, 29, 108, 77), 17, WHITE, True)
        for i, (target, _, label) in enumerate(PAGES_INFO):
            self.nav("nav_" + str(i), target, label, (14, 139 + i*53, 182, 43), target == self.name)
        self.text("rail_caption", "Historical workforce\nAttrition study", (14, 793, 182, 73), 11, NAVY,
                  background=ICE, radius=12)
        self.text("header_panel", "", (218, 6, 1370, 100), 10, background=WHITE, layer=True)
        self.text("header_rule", "", (218, 6, 5, 100), 10, background=BLUE, layer=True)
        self.text("heading", title, (230, 14, 960, 54), 29, INK, True)
        self.text("question", question, (230, 70, 1348, 36), 13, MUTED)
        for i, (label, field, table) in enumerate(slicers):
            self.slicer("scope_" + str(i), label, column(field, table), (1290 - i*230, 108, 287 if i == 0 else 212, 74))
        self.text("brand_mark", "▂▅▇", (133, 35, 50, 55), 16, WHITE, True,
                  background=BLUE, radius=9)

    def visual(self, name, kind, box, roles=None, title=None, sort=None, objects=None,
               vco=None, layer=False, title_size=14):
        x, y, w, h = box
        if x < 0 or y < 0 or x + w > 1600 or y + h > 900:
            raise ValueError(f"{self.name}/{name} outside canvas")
        if not layer:
            for other, (ox, oy, ow, oh) in self.boxes:
                if x < ox+ow and x+w > ox and y < oy+oh and y+h > oy:
                    raise ValueError(f"{self.name}/{name} overlaps {other}")
            self.boxes.append((name, box))
        visual = {"visualType": kind, "drillFilterOtherVisuals": False}
        if roles:
            visual["query"] = {"queryState": {
                role: {"projections": [dict(field, active=True) if role in ("Category", "Rows", "Columns") else field
                                       for field in fields]} for role, fields in roles.items()
            }}
        if sort:
            field, direction = sort
            visual["query"]["sortDefinition"] = {"sort": [{"field": field["field"], "direction": direction}],
                                                  "isDefaultSort": False}
        if objects:
            visual["objects"] = objects
        container = {}
        if kind not in ("textbox", "actionButton"):
            container = {"background": fmt(show=literal(True), color=color(WHITE), transparency=literal(0)),
                         "border": fmt(show=literal(True), color=color(EDGE), radius=literal(8))}
        if kind == "card":
            container["background"] = fmt(show=literal(True), color=color("#F8FBFF"), transparency=literal(0))
            container["border"] = fmt(show=literal(True), color=color("#A9CCE9"), radius=literal(14))
        if title:
            text = literal(title) if isinstance(title, str) else {"expr": title["field"]}
            container["title"] = fmt(show=literal(True), text=text, fontSize=literal(title_size),
                                     bold=literal(True), fontColor=color(INK), fontFamily=literal("Segoe UI"))
            container["subTitle"] = fmt(show=literal(False))
        container.update(vco or {})
        if container:
            visual["visualContainerObjects"] = container
        write_json(self.folder / "visuals" / name / "visual.json", {
            "$schema": f"{SCHEMA}/visualContainer/2.8.0/schema.json", "name": name,
            "position": {"x": x, "y": y, "width": w, "height": h, "z": self.index*1000, "tabOrder": self.index*1000},
            "visual": visual,
        })
        self.index += 1

    def nav(self, name, target, label, box, active):
        glyphs = {"Home": "⌂", "Overview": "▦", "Working conditions": "◷", "Compensation": "↗",
                  "Experience": "✦", "Segmentation": "▤",
                  "Business implications": "➜", "Predictive analytics": "◈", "Retention strategy": "✓"}
        captions = {"Working conditions": "Workload", "Predictive analytics": "Predictive",
                    "Business implications": "Priorities", "Retention strategy": "Retention"}
        caption = f"{glyphs[label]}  {captions.get(label, label)}"
        self.visual(name, "actionButton", box, objects={
            "outline": fmt(show=literal(False)),
            "fill": button_style(fillColor=color(BLUE if active else ICE), transparency=literal(0)),
            "text": button_style(text=literal(caption), fontFamily=literal("Segoe UI"),
                                 fontSize=literal(13), fontColor=color(WHITE if active else NAVY),
                                 horizontalAlignment=literal("center")),
        }, vco={"border": fmt(show=literal(True), color=color(BLUE if active else EDGE), radius=literal(12)),
                "visualLink": fmt(show=literal(True), type=literal("PageNavigation"), navigationSection=literal(target)),
                "general": fmt(altText=literal("Go to " + label))})

    def text(self, name, text, box, size, fg=INK, bold=False, background=None, layer=False, radius=None):
        style = {"fontSize": f"{size}pt", "fontFamily": "Segoe UI", "color": fg}
        if bold:
            style["fontWeight"] = "bold"
        paragraphs = [{"textRuns": [{"value": line, "textStyle": style}]} for line in text.split("\n")]
        container = {"background": fmt(show=literal(True), color=color(background), transparency=literal(0))} if background else {}
        if radius is not None:
            container["border"] = fmt(show=literal(True), color=color(background), radius=literal(radius))
        self.visual(name, "textbox", box, objects={"general": fmt(paragraphs=paragraphs)}, vco=container, layer=layer)

    def insight(self, text, y=773):
        self.text("insights_panel", "", (224, y-5, 1354, 895-y), 10, background=WHITE, layer=True)
        self.text("insights_rule", "", (224, y-5, 4, 895-y), 10, background=BLUE, layer=True)
        self.text("insights_header", "KEY INSIGHTS", (230, y, 400, 29), 12, BLUE, True)
        if self.has_matrix:
            self.text("heatmap_key", "Heatmap · orange: ≥+5 pp | blue: ≤−5 pp | grey / *: n<50",
                      (719, y, 853, 29), 11, MUTED)
        self.text("insights_body", text, (230, y+32, 1348, 900-y-41), 14, INK)

    def slicer(self, name, label, field, box, single=False):
        self.visual(name, "slicer", box, {"Values": [dict(field, active=True)]}, objects={
            "data": fmt(mode=literal("Dropdown")),
            "header": fmt(show=literal(True), text=literal(label), fontColor=color(NAVY)),
            "selection": fmt(singleSelect=literal(single), selectAllCheckboxEnabled=literal(False)),
        })

    def scope(self, width=800):
        self.visual("current_scope", "card", (230, 111, width, 72),
                    {"Values": [measure("Scope Summary")]}, objects={
                        "labels": fmt(color=color(NAVY), fontSize=literal(13)),
                        "categoryLabels": fmt(show=literal(False)),
                    })

    def card(self, name, field, title, box, emphasis=False):
        rules = {"labels": fmt(color=color(ALERT if emphasis else NAVY), fontSize=literal(21)),
                 "categoryLabels": fmt(show=literal(False))}
        self.visual(name, "card", box, {"Values": [field]}, title, objects=rules, title_size=12)

    def chart(self, name, title, axis, values, box, kind="clusteredColumnChart",
              sort=None, tips=(), series=None, scalar=False, accent=None):
        roles = {"Category": [axis], "Y": values}
        if series:
            roles["Series"] = [series]
        if tips:
            roles["Tooltips"] = list(tips)
        objects = {"categoryAxis": fmt(showAxisTitle=literal(False)),
                   "valueAxis": fmt(showAxisTitle=literal(False)),
                   "legend": fmt(show=literal(bool(series)), position=literal("Top"))}
        if scalar:
            objects["categoryAxis"] = fmt(axisType=literal("Scalar"), start=literal(0), end=literal(1),
                                          showAxisTitle=literal(True), titleText=literal("False positive rate"))
            objects["valueAxis"] = fmt(start=literal(0), end=literal(1), showAxisTitle=literal(True),
                                      titleText=literal("True positive rate"))
        if accent:
            objects["dataPoint"] = fmt(defaultColor=color(accent))
        self.visual(name, kind, box, roles, title, sort, objects)

    def rate(self, name, title, field, box, horizontal=False, by_rate=False):
        key = measure("Attrition Rate") if by_rate else column(field)
        self.chart(name, title, column(field), [measure("Attrition Rate")], box,
                   "clusteredBarChart" if horizontal else "clusteredColumnChart",
                   (key, "Descending" if by_rate else "Ascending"),
                   (measure("Total Employees"), measure("Attrition Count"), measure("Gap vs Company")),
                   accent=NAVY)

    def compared_rates(self, name, title, field, group, box, horizontal=False):
        axis = column(field)
        self.chart(name, title, axis, [measure("Attrition Rate")], box,
                   "clusteredBarChart" if horizontal else "clusteredColumnChart",
                   sort=(axis, "Ascending"), series=column(group),
                   tips=(measure("Attrition Count"), measure("Total Employees"), measure("Gap vs Company")))

    def exits_and_rate(self, name, field, box, sort_by_exits=False):
        axis = column(field)
        exits = measure("Attrition Count")
        self.visual(name, "lineClusteredColumnComboChart", box,
                    {"Category": [axis], "Y": [exits], "Y2": [measure("Attrition Rate")],
                     "Tooltips": [measure("Total Employees"), measure("Gap vs Company")]},
                    f"{FIELDS[field]} · columns: exits | line: rate",
                    (exits, "Descending") if sort_by_exits else (axis, "Ascending"),
                    {"legend": fmt(show=literal(True), position=literal("Top"))})

    def table(self, name, title, columns, box, sort=None, grow_to_fit=False, widths=None):
        headers = {"fontColor": color(NAVY), "fontSize": literal(13)}
        if grow_to_fit:
            headers.update(autoSizeColumnWidth=literal(True), columnAdjustment=literal("growToFit"))
        if widths:
            if len(widths) != len(columns) or sum(widths) > box[2] - 20:
                raise ValueError(f"{name}: table widths exceed its usable canvas")
            headers.update(autoSizeColumnWidth=literal(False), columnAdjustment=literal("fixedWidth"),
                           wordWrap=literal(True))
        objects = {
            "grid": fmt(gridVertical=literal(False), rowPadding=literal(7)),
            "columnHeaders": fmt(**headers),
            "values": fmt(fontSize=literal(12), wordWrap=literal(bool(widths))),
            "total": fmt(totals=literal(False)),
        }
        if widths:
            objects["columnWidth"] = [
                {"selector": {"metadata": field["queryRef"]}, "properties": {"value": literal(width)}}
                for field, width in zip(columns, widths)
            ]
        self.visual(name, "tableEx", box, {"Values": columns}, title, sort, objects)

    def matrix(self, name, title, rows, cols, box):
        self.has_matrix = True
        metric = measure("Cell Evidence")
        self.visual(name, "pivotTable", box,
                    {"Rows": [column(rows)], "Columns": [column(cols)],
                     "Values": [dict(metric, displayName="Rate · exits/n · gap")]}, title, objects={
            "grid": fmt(gridVertical=literal(False), rowPadding=literal(6)),
            "columnHeaders": fmt(fontColor=color(NAVY), autoSizeColumnWidth=literal(True),
                                 columnAdjustment=literal("growToFit")),
            "rowHeaders": fmt(fontColor=color(INK)),
            "values": [{"selector": {"metadata": metric["queryRef"], "data": [{"dataViewWildcard": {"matchingOption": 1}}]},
                        "properties": {"backColor": {"solid": {"color": {"expr": measure("Cell Background")["field"]}}}}}],
            "subTotals": fmt(rowSubtotals=literal(False), columnSubtotals=literal(False)),
        }, vco={"stylePreset": fmt(name=literal("None"))})


def theme():
    themes = REPORT / "StaticResources" / "RegisteredResources"
    write_json(themes / "HR_Corporate.json", {"name": "HR Corporate",
        "dataColors": [BLUE, NAVY, "#6499CA", "#417DA1", "#90BCE0", "#536D8A"],
        "foreground": INK, "background": WHITE, "tableAccent": BLUE,
        "textClasses": {"label": {"fontFace": "Segoe UI"}, "title": {"fontFace": "Segoe UI"},
                        "callout": {"fontFace": "Segoe UI Semibold"}}})
    path = REPORT / "definition" / "report.json"
    report = json.loads(path.read_text(encoding="utf-8-sig"))
    report["themeCollection"]["customTheme"] = {"name": "HR_Corporate",
        "reportVersionAtImport": {"report": "3.1.0", "page": "2.1.0", "visual": "2.8.0"},
        "type": "RegisteredResources"}
    packages = [a for a in report["resourcePackages"] if a["name"] != "RegisteredResources"]
    packages.append({"name": "RegisteredResources", "type": "RegisteredResources", "items": [
        {"name": "HR_Corporate", "path": "HR_Corporate.json", "type": "CustomTheme"}]})
    report["resourcePackages"] = packages
    write_json(path, report)


def attr(frame, field, value):
    matches = frame.loc[frame[field].eq(value), "leaver"]
    return (f"{matches.mean():.1%} ({matches.sum():,}/{len(matches):,}; "
            f"{100*(matches.mean()-frame.leaver.mean()):+.1f} pp)")


def create_report():
    expected = {key for key, _, _ in PAGES_INFO}
    known = expected | {"attrition", "deep_dive"}
    for name in known:
        folder = PAGES / name
        if folder.exists() and folder.resolve().parent == PAGES.resolve():
            shutil.rmtree(folder)
    data = business_fields(pd.read_csv(RESULTS / "employee_analysis.csv"))
    cohorts = evidence(data).set_index("Cohort")
    run = json.loads((RESULTS / "model_run.json").read_text(encoding="utf-8"))
    model = pd.read_csv(RESULTS / "model_metrics.csv").set_index("Model")
    dept = (("Department", "department", HR),)
    count, leavers, rate = (measure(name) for name in ("Total Employees", "Attrition Count", "Attrition Rate"))
    scope_y = 193
    gap = 14
    width = 1348
    tri = 440
    half = 667

    def tile(index, y, h):
        return (230 + index*(tri+gap), y, tri, h)

    def pair(index, y, h):
        return (230 + index*(half+gap), y, half, h)

    def cohort(name):
        r = cohorts.loc[name]
        return (f"{r.Rate:.1%} ({int(r.Leavers):,}/{int(r.Employees):,}; "
                f"{r.CompanyGapPP:+.1f} pp{' · small N' if r.SmallSample else ''})")

    def leading(family):
        return next(label for label in cohorts.index if label.startswith(family + ": "))

    p = Page(0, "Where should leaders investigate attrition first?")
    p.text("intro", "Start with the observed workforce. Compare rates and exit counts, then examine combinations "
           "and decide which ideas warrant a pilot.", (230, 125, 1348, 65), 19, INK, background=WHITE)
    routes = [
        ("01  BUSINESS OVERVIEW", "How big is the issue? Compare scope, rate and exit volume.", 1),
        ("02  ATTRITION ANALYSIS", "Which working conditions and travel patterns occur together?", 2),
        ("03  DEEP DIVE", "Compare career, experience and overlapping employee segments.", 5),
        ("04  BUSINESS IMPLICATIONS", "Translate evidence into priority, action and monitoring.", 6),
        ("05  RETENTION STRATEGY", "Test the cost implications of a hypothetical retention target.", 7),
        ("RESEARCH APPENDIX", "Read the aggregate model assessment and its limits.", 8),
    ]
    for i, (heading, body, destination) in enumerate(routes):
        x, y, w, h = tile(i % 3, 218 + i//3 * 248, 215)
        p.text("route_" + str(i), heading + "\n" + body, (x, y, w, h), 18, INK, background=WHITE, layer=True)
        target, _, label = PAGES_INFO[destination]
        p.nav("route_link_" + str(i), target, label, (x+12, y+151, w-24, 44), False)
    p.insight("Observed data, planning assumptions and model evaluation have separate pages. "
              "Use Department and topic slicers to explore. Gaps use the full-company sample rate.")

    p = Page(1, "Which departments contribute the most exits, and where is the rate above baseline?", dept)
    p.scope()
    kpis = [("♟", "Total Employees"), ("↗", "Attrition Count"), ("◉", "Attrition Rate"),
            ("✓", "Retained Employees"), ("◷", "Average Tenure"), ("¤", "Average Monthly Income")]
    for i, (icon, key) in enumerate(kpis):
        label = f"{key} (VND)" if key == "Average Monthly Income" else key
        p.card("kpi_"+str(i), measure(key), f"{icon}  {label}", (230+i*226, scope_y, 218, 112),
               emphasis=key in ("Attrition Count", "Attrition Rate"))
    p.visual("mix", "donutChart", (230, 320, 302, 208),
             {"Category": [column("gender")], "Y": [count], "Tooltips": [leavers, rate, measure("Gap vs Company")]},
             "Workforce composition by gender")
    p.exits_and_rate("age_pattern", "age", (547, 320, 1031, 208))
    p.exits_and_rate("department", "department", (230, 543, 785, 210), sort_by_exits=True)
    p.rate("role", measure("Role Rate Title"), "role", (1030, 543, 548, 210), True, True)
    p.insight(f"Full sample · HR: {attr(data, 'department', 'Human Resources')}. R&D: "
              f"{attr(data, 'department', 'Research & Development')}. Read local rates alongside exit volume.")

    p = Page(2, "Does longer distance or a specific travel and workload pattern warrant a pilot?", dept)
    p.scope()
    p.exits_and_rate("distance", "commute", pair(0, scope_y, 278))
    p.exits_and_rate("travel", "travel", pair(1, scope_y, 278))
    p.compared_rates("commute_travel", "Commute distance within each travel group",
                     "commute", "travel", pair(0, 486, 267))
    p.matrix("tenure_hours", "Tenure × recorded hours · * fewer than 50 profiles",
             "tenure", "hours", pair(1, 486, 267))
    p.insight(f"Full sample · Frequent travel, 0–4 km: {cohort(leading('Commute × travel'))}; "
              f"20+ km: {cohort('Frequent travel + long commute')}. Audit rosters and trips before proposing a commute benefit.")

    p = Page(3, "Does the pay pattern hold within job level and promotion history?",
             (*dept, ("Job Level", "level", HR), ("Years since promotion", "promotion", HR)))
    p.scope(width=570)
    p.rate("income", "Monthly income (VND) · compare using level and promotion filters", "pay", (230, scope_y, 788, 245))
    p.visual("role_mix", "treemap", (1033, scope_y, 545, 245),
             {"Group": [column("role")], "Values": [count], "Tooltips": [rate, leavers, measure("Gap vs Company")]},
             "Workforce mix by job role")
    p.exits_and_rate("tenure", "tenure", tile(0, 453, 300))
    p.rate("promotion", "Attrition by time since promotion", "promotion", tile(1, 453, 300))
    p.matrix("hike_training", "Salary hike × training sessions last year · * fewer than 50 profiles",
             "hike", "training", tile(2, 453, 300))
    p.insight(f"Full sample · Level 2, 30m+ VND, 0 years since promotion: "
              f"{cohort(leading('Pay × job level × promotion history'))}. Hike <15%, 1–2 sessions: "
              f"{cohort(leading('Hike × training'))}. Audit role mix before changing policy.")

    p = Page(4, "Does low satisfaction still matter when involvement is high?", dept)
    p.scope()
    for i, (key, label) in enumerate((("env_sat", "Environment satisfaction"),
                                      ("job_sat", "Job satisfaction"), ("balance", "Work-life balance"))):
        p.rate(key, f"Attrition rate by {label.lower()}", key, (230, scope_y+i*189, 486, 182), horizontal=True)
    p.exits_and_rate("involvement", "involvement", (731, scope_y, 847, 251))
    p.compared_rates("involvement_satisfaction", "Job satisfaction within each involvement level",
                     "involvement", "job_sat", (731, 459, 847, 294))
    p.insight(f"Full sample · Low job and environment scores: {cohort('Low job + low environment satisfaction')}. "
              f"High involvement with low job satisfaction: {cohort(leading('Involvement × job satisfaction'))}. Test themes in listening sessions.")

    p = Page(5, "Which combined profiles have both a high rate and enough exits to investigate?",
             (*dept, ("Tenure", "tenure", HR), ("Compare cohorts", "Cohort", COHORT)))
    p.scope(width=570)
    p.table("priority", measure("Cohort Title"), [column("Cohort", COHORT),
            *[measure(n, COHORT) for n in ("Cohort Total Employees", "Cohort Attrition Count",
                                           "Cohort Attrition Rate", "Cohort Gap", "Cohort Observed Excess", "Cohort Evidence")],
            column("Research Follow-up", COHORT)],
            (230, 531, 1348, 222), (measure("Cohort Observed Excess", COHORT), "Descending"), grow_to_fit=True)
    p.visual("rate_volume", "scatterChart", (230, scope_y, 1348, 322),
             {"Category": [column("Cohort", COHORT)],
              "X": [measure("Cohort Attrition Rate", COHORT)], "Y": [measure("Cohort Attrition Count", COHORT)],
              "Size": [measure("Cohort Total Employees", COHORT)],
              "Tooltips": [measure("Cohort Gap", COHORT), measure("Cohort Evidence", COHORT)]},
             "Cohort trade-off · X: rate | Y: exits | bubble: profile count")
    p.insight(f"Full sample · Research Scientists aged 25–34: {cohort(leading('Age × job role'))}; "
              f"early-tenure HR: {cohort('HR + early tenure')}. Age is descriptive. Cohorts overlap.")

    p = Page(6, "Which issues justify a pilot, investigation or ongoing monitoring?", dept)
    p.scope()
    action_cols = [column("Business Issue", ACTIONS), measure("Supporting Evidence", ACTIONS),
                   dict(measure("Benchmark Excess", ACTIONS), displayName="Excess"),
                   column("Business Impact", ACTIONS),
                   column("Recommended Action", ACTIONS), measure("Priority Level", ACTIONS),
                   column("Monitoring KPI", ACTIONS)]
    excess = measure("Benchmark Excess", ACTIONS)
    p.chart("priority_volume", "Observed exits above benchmark by business issue",
            column("Business Issue", ACTIONS), [excess], (230, scope_y, 1348, 227),
            kind="clusteredBarChart", sort=(excess, "Descending"),
            tips=(measure("Action Rate", ACTIONS), measure("Action Exits", ACTIONS),
                  measure("Action Profiles", ACTIONS), measure("Action Gap", ACTIONS),
                  measure("Priority Level", ACTIONS)), accent=BLUE)
    p.table("action_register", "Evidence-to-action register · observed data", action_cols,
            (230, 434, 1348, 205), (excess, "Descending"),
            widths=[165, 170, 77, 208, 251, 151, 281])
    p.text("priority_rules", "Priority rules · benchmark: 16.12% for this snapshot\n"
           "Minimum 50 profiles. P1: gap ≥5 pp and ≥35 above-benchmark exits. "
           "P2: same gap and ≥15 exits. P3: monitor. Small samples need validation.",
           (230, 655, 1348, 98), 15, INK, background=ICE)
    p.insight(f"Full sample · Early tenure: {cohort('All early-tenure profiles')}; long days and frequent travel: "
              f"{cohort('Long days + frequent travel')}. Excess is above a descriptive benchmark, not a preventable exit estimate.")

    p = Page(8, "How much ranking signal remains after grouping repeated profiles?",
             (("Model", "Model", ML),))
    roc_auc = model_chart_metric("Test_ROC_AUC", "ROC-AUC")
    pr_auc = model_chart_metric("Test_PR_AUC", "PR-AUC")
    p.visual("model_comparison", "clusteredBarChart", pair(0, scope_y, 296),
             {"Category": [column("Model", ML)], "Y": [roc_auc, pr_auc],
              "Tooltips": [model_chart_metric("Test_AP", "Average precision"),
                           model_chart_metric("Recall", "Recall at 0.50"),
                           model_chart_metric("Precision", "Precision at 0.50"),
                           model_chart_metric("F1", "F1 at 0.50")]},
             "Model comparison · held-out ROC-AUC and PR-AUC",
             (roc_auc, "Descending"), objects={
                 "legend": fmt(show=literal(True), position=literal("Top")),
                 "valueAxis": fmt(start=literal(0), end=literal(1)),
             })
    p.chart("roc", "Held-out ROC curve", column("False Positive Rate", ROC),
            [measure("True Positive Rate", ROC)], pair(1, scope_y, 296), kind="lineChart",
            series=column("Model", ML), sort=(column("False Positive Rate", ROC), "Ascending"), scalar=True)
    p.chart("importance", "Random Forest · permutation importance on test",
            column("Feature", IMPACT), [measure("AP decrease", IMPACT)], (230, 504, 390, 251),
            kind="clusteredBarChart", sort=(measure("AP decrease", IMPACT), "Descending"), accent=BLUE)
    scores = [model_metric(source, label) for source, label in (
        ("Test_AP", "Test AP"),
        ("Precision", "Precision"), ("Recall", "Recall"), ("F1", "F1-score"), ("CV_AP", "CV AP"),
    )]
    p.table("scores", "Held-out metrics at threshold 0.50", [column("Model", ML), *scores],
            (634, 504, 540, 251), (scores[-1], "Descending"), grow_to_fit=True)
    p.table("confusion", "Confusion matrix counts", [column("Model", ML),
            *[model_metric(n, n) for n in ("TP", "FP", "FN", "TN")]], (1188, 504, 390, 251), grow_to_fit=True)
    p.insight(f"Aggregate research only • Test: {run['Test']} profiles, {run['TestLeavers']} exits. "
              f"Random Forest leads CV AP ({model.loc['Random Forest', 'CV_AP']:.3f}); "
              f"Logistic Regression finds {model.loc['Logistic Regression', 'Recall']:.1%} at 0.50. "
              "Historic labels and feature timing limit operational use.")

    p = Page(7, "What would a relative reduction be worth under explicit planning assumptions?", dept)
    p.text("scenario_help", "SCENARIO ASSUMPTIONS  ·  Relative reduction × observed exits", (230, 116, 1048, 60), 16, BLUE, True)
    parameters = [("Relative reduction (default 10%)", "Reduction", REDUCTION),
                  ("Cost per exit (default 30m VND)", "Cost per Exit", COST),
                  ("Program budget (default 900m VND)", "Budget", BUDGET)]
    for i, (label, field, entity) in enumerate(parameters):
        p.slicer("parameter_"+str(i), label, column(field, entity), tile(i, scope_y, 77), single=True)
    cards = [("Observed attrition rate", "Attrition Rate"), ("Simulated attrition rate", "Simulated Attrition Rate"),
             ("Expected exits avoided", "Expected Exits Avoided"), ("Gross avoided cost · VND", "Gross Value VND Millions"),
             ("Net scenario value · VND", "Net Value VND Millions")]
    for i, (label, key) in enumerate(cards):
        p.card("scenario_"+str(i), measure(key), label, (230+i*272, 287, 260, 115), i == 0)
    p.card("observed_baseline", measure("Attrition Count"), measure("Scenario Title"), (230, 419, 440, 98))
    p.text("definition", "ASSUMPTIONS ONLY\nExpected avoided exits can be fractional. Gross value = exits avoided × cost per exit. "
           "Net value = gross value − program budget. Planning values use 1 INR = 300 VND (fixed).",
           (684, 419, 894, 98), 14, INK, background=ICE)
    p.visual("scenario_gauge", "gauge", pair(0, 534, 217),
             {"Y": [measure("Simulated Attrition Rate")], "TargetValue": [measure("Attrition Rate")]},
             "Simulated attrition rate · marker: observed rate")
    p.text("pilot_measurement", "MEASURE THE PILOT\nUse the priority register to pick a pilot. "
           "For onboarding, track 90-day exits per eligible cohort and check-in completion. "
           "For travel rotation, track work schedules, exits and service levels.",
           pair(1, 534, 217), 16, INK, background=WHITE)
    p.insight("The observed baseline responds to the department filter. The what-if grid is a planning calculator with "
              "user-supplied assumptions. An actual ROI estimate requires measured intervention effects and costs.")

    names = [key for key, _, _ in PAGES_INFO]
    write_json(PAGES / "pages.json", {"$schema": f"{SCHEMA}/pagesMetadata/1.1.0/schema.json",
                                     "pageOrder": names, "activePageName": names[0]})
    theme()
    finalize(PAGES, REPORT, write_json, literal, fmt, color, SCHEMA, NAVY, BLUE)
    print("Built 6 visible Power BI pages and 6 hidden pages.")


if __name__ == "__main__":
    create_model()
    create_report()

