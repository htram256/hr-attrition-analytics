"""Finalize navigation and the six business-facing PBIP pages."""
import json
from copy import deepcopy

VISIBLE = ("home", "26de98a4ada439d38b24", "working_conditions", "experience",
           "segmentation", "strategy", "models")
HIDDEN = ("workload_detail", "compensation", "implications", "strategy_detail", "model_detail")
ICONS = (
    '<circle cx="12" cy="7" r="4"/><path d="M4 21v-2a5 5 0 0 1 5-5h6a5 5 0 0 1 5 5v2"/>',
    '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 10h18M10 10v11"/>',
    '<path d="M3 3v18h18M6 16l4-5 4 2 6-7M17 6h3v3"/>',
    '<path d="M12 20 4 12a5 5 0 0 1 8-6 5 5 0 0 1 8 6z"/>',
    '<circle cx="9" cy="8" r="3"/><path d="M2 20v-2c0-2 3-4 7-4s7 2 7 4v2M17 5a3 3 0 0 1 0 6m1 3c3 1 4 2 4 5"/>',
    '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    '<path d="M12 20V4M12 5a4 4 0 0 0-7 2 4 4 0 0 0-1 7 4 4 0 0 0 8 5m0-14a4 4 0 0 1 7 2 4 4 0 0 1 1 7 4 4 0 0 1-8 5M7 10l2 2m8-2-2 2"/>',
)


def finalize(pages, report, write, literal, fmt, color, schema, navy, blue):
    def read(p):
        return json.loads(p.read_text(encoding="utf-8-sig"))

    def visual(page, name):
        return pages / page / "visuals" / name / "visual.json"

    def replace(page, name, data, box=None):
        data = deepcopy(data)
        data["name"] = name
        if box is not None:
            data["position"].update(zip(("x", "y", "width", "height"), box))
        write(visual(page, name), data)

    def text(page, name, label, paragraph=0):
        path = visual(page, name)
        data = read(path)
        runs = data["visual"]["objects"]["general"][0]["properties"]["paragraphs"][paragraph]["textRuns"]
        runs[0]["value"] = label
        write(path, data)

    def remove(page, name):
        path = visual(page, name)
        path.unlink()
        path.parent.rmdir()

    for source, target in (("working_conditions", "workload_detail"), ("strategy", "strategy_detail"),
                           ("models", "model_detail")):
        for path in (pages / source).rglob("*.json"):
            dest = pages / target / path.relative_to(pages / source)
            data = read(path)
            if path.name == "page.json":
                data["name"] = target
            write(dest, data)

    titles = {"home": "Home", VISIBLE[1]: "Workforce Overview", VISIBLE[2]: "Attrition Drivers",
              "workload_detail": "Working Conditions & Workload", "strategy_detail": "What-if Detail",
              "model_detail": "Model Scores Detail"}
    for page in (*VISIBLE, *HIDDEN):
        path = pages / page / "page.json"
        data = read(path)
        data["displayName"] = titles.get(page, data["displayName"])
        if page in HIDDEN or page == "home":
            data["visibility"] = "HiddenInViewMode"
        write(path, data)
        if page in titles:
            text(page, "heading", titles[page])

    replace(VISIBLE[2], "compensation_summary", read(visual("compensation", "income")), (230, 486, 667, 267))
    remove(VISIBLE[2], "commute_travel")
    remove(VISIBLE[1], "current_scope")
    text(VISIBLE[1], "question", "What does the workforce snapshot show about headcount and attrition?")
    text(VISIBLE[2], "question", "Which travel, workload and compensation patterns warrant follow-up?")
    text(VISIBLE[2], "insights_body", "Full sample: frequent travel with a 0-4 km commute had 102/303 exits (33.7%, +17.5 pp). "
         "At job level 2, the INR 100k+ band with 0 years since promotion had 33/105 (31.4%, +15.3 pp).")
    text("strategy", "question", "Which retention pilot should we test, and what would a reduction be worth?")
    text("strategy", "scenario_help", "INSIGHT AND ACTION  |  Observed evidence and pilot priorities")
    replace("strategy", "scenario_help", read(visual("strategy", "scenario_help")), (230, 116, 575, 56))
    replace("strategy", "action_register", read(visual("implications", "action_register")), (230, 190, 1348, 209))
    for i in range(3):
        replace("strategy", f"parameter_{i}", read(visual("strategy", f"parameter_{i}")), (230+i*454, 437, 440, 70))
    for i, metric in enumerate((0, 1, 2, 4)):
        name = f"scenario_{metric}"
        replace("strategy", name, read(visual("strategy", name)), (230+i*341, 526, 325, 112))
    replace("strategy", "definition", read(visual("strategy", "definition")), (230, 655, 1348, 98))
    text("strategy", "definition", "SIMULATION ASSUMPTIONS")
    text("strategy", "definition",
         "Expected exits avoided = observed exits × relative reduction. Estimated net value = avoided exits × cost per exit − budget. Actual impact requires a measured pilot.",
         paragraph=1)
    for name in ("observed_baseline", "pilot_measurement", "scenario_gauge", "scenario_3"):
        remove("strategy", name)
    remove("models", "scores")
    replace("models", "importance", read(visual("models", "importance")), (230, 504, 667, 251))
    replace("models", "confusion", read(visual("models", "confusion")), (911, 504, 667, 251))
    text("models", "insights_body",
         "Full test set: Logistic Regression detects 65.6% of exits; Random Forest detects 30.4% at 0.50. Historical test results support group-level research.")

    template = read(visual("home", "route_link_0"))
    names = {page:read(pages/page/"page.json")["displayName"] for page in (*VISIBLE,*HIDDEN)}
    def link(target):
        return fmt(show=literal(True), type=literal("PageNavigation"), navigationSection=literal(target),
                   tooltip=literal(names[target]))

    def detail(page, name, target, box, caption=None):
        item = deepcopy(template)
        item["visual"]["objects"]["text"][1]["properties"]["text"] = literal(caption or names[target])
        item["visual"]["visualContainerObjects"]["visualLink"] = link(target)
        item["visual"]["visualContainerObjects"]["general"] = fmt(altText=literal(names[target]))
        replace(page, name, item, box)

    detail(VISIBLE[2], "detail_workload", "workload_detail", (1038, 112, 118, 63), "Workload")
    detail(VISIBLE[2], "detail_compensation", "compensation", (1165, 112, 115, 63), "Pay detail")
    detail("strategy", "detail_actions", "implications", (1040, 116, 235, 56))
    detail("strategy", "detail_what_if", "strategy_detail", (818, 116, 210, 56))
    detail("models", "detail_scores", "model_detail", (1040, 116, 235, 56))
    replace("strategy", "what_if_heading", read(visual("strategy", "scenario_help")), (230, 402, 1348, 32))
    text("strategy", "what_if_heading", "FINANCIAL IMPACT  |  What-if assumptions")
    for i, target in enumerate((*VISIBLE[1:5], "strategy", "models")):
        path = visual("home", f"route_link_{i}")
        item = read(path)
        item["visual"]["visualContainerObjects"]["visualLink"] = link(target)
        item["visual"]["visualContainerObjects"]["general"] = fmt(altText=literal(names[target]))
        item["visual"]["objects"]["text"][1]["properties"]["text"] = literal(("Retention" if target=="strategy" else names[target]))
        write(path, item)
    for i, label in enumerate(("WORKFORCE OVERVIEW", "ATTRITION DRIVERS", "EMPLOYEE EXPERIENCE",
                               "EMPLOYEE SEGMENTATION", "RETENTION AND WHAT-IF", "PREDICTIVE ANALYTICS")):
        text("home", f"route_{i}", label)
    for i, body in enumerate(("Compare headcount, departure counts and rates.",
                              "Explore commute, workload and pay patterns.",
                              "Compare satisfaction and job involvement.",
                              "Find groups with both elevated rates and material exit counts.",
                              "Connect observed evidence to pilots and simulated costs.",
                              "Compare validated model performance and limitations.")):
        text("home", f"route_{i}", body, paragraph=1)

    meta = report/"definition"/"report.json"
    config = read(meta)
    package = next(p for p in config["resourcePackages"] if p["name"]=="RegisteredResources")
    package["items"] = [i for i in package["items"] if not i["name"].startswith("hr-nav-")]
    assets = report/"StaticResources"/"RegisteredResources"
    for i, drawing in enumerate(ICONS):
        for active in (False, True):
            item = f"hr-nav-{i}-{int(active)}.svg"
            fill, stroke = (blue, "#fff") if active else ("#E2EFFA", navy)
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="10" fill="{fill}"/><g transform="translate(12 12)" fill="none" stroke="{stroke}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{drawing}</g></svg>'
            (assets/item).write_text(svg, encoding="utf-8")
            package["items"].append({"name":item,"path":item,"type":"Image"})
    write(meta, config)

    for page in (*VISIBLE,*HIDDEN):
        for path in list((pages/page/"visuals").glob("*/visual.json")):
            name = path.parent.name
            if name.startswith(("nav_", "icon_")) or name in {"rail","rail_rule","brand","brand_mark","brand_tile","rail_caption"}:
                path.unlink()
                path.parent.rmdir()
                continue
            item = read(path)
            box = item["position"]
            box["x"] = round(92 + (box["x"]-218)*1.09, 2)
            box["width"] = round(box["width"]*1.09, 2)
            write(path,item)
        for i,target in enumerate(VISIBLE):
            brand = target == "home"
            item=f"hr-nav-{i}-{int(brand or page==target)}.svg"
            y=25 if brand else 127+(i-1)*74
            image={"$schema":f"{schema}/visualContainer/2.8.0/schema.json",
                   "position":{"z":900000+i*2,"tabOrder":900000+i*2},
                   "visual":{"visualType":"image","objects":{"general":fmt(),"image":fmt(sourceFile={"image":{
                       "name":literal(item),"url":{"expr":{"ResourcePackageItem":{"PackageName":"RegisteredResources","PackageType":1,"ItemName":item}}},
                       "scaling":literal("Fit")}})},"visualContainerObjects":{"title":fmt(show=literal(False))}}}
            if brand:
                image["visual"]["visualContainerObjects"]["general"] = fmt(altText=literal("People Analytics"))
            replace(page,f"icon_{i}",image,(14,y,48,48))
            if brand:
                continue
            button=deepcopy(template)
            button["position"].update(z=900001+i*2,tabOrder=900001+i*2)
            button["visual"]["objects"]={"fill":fmt(show=literal(False)),"text":fmt(show=literal(False)),"outline":fmt(show=literal(False))}
            button["visual"]["visualContainerObjects"]={"visualLink":link(target),"general":fmt(altText=literal(names[target]))}
            replace(page,f"nav_{i}",button,(14,y,48,48))
    write(pages/"pages.json",{"$schema":f"{schema}/pagesMetadata/1.1.0/schema.json",
                              "pageOrder":[*VISIBLE[1:],*HIDDEN,"home"],"activePageName":VISIBLE[1]})
