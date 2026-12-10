"""Read immutable sources, normalize the clocks, and integrate in SQL Server."""
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
SOURCES = {
    "EmployeeGeneral": "general_data.csv",
    "EmployeeSurvey": "employee_survey_data.csv",
    "ManagerSurvey": "manager_survey_data.csv",
}


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_sources():
    tables = {}
    audit = {}
    for table, filename in SOURCES.items():
        frame = pd.read_csv(DATA / filename)
        if frame.EmployeeID.isna().any() or frame.EmployeeID.duplicated().any():
            raise ValueError(f"Invalid EmployeeID in {filename}")
        for column in frame.select_dtypes(include="object"):
            frame[column] = frame[column].str.strip().replace("", None)
        tables[table] = frame
        audit[filename] = {"rows": len(frame), "missing": frame.isna().sum().to_dict()}
    general_ids = tables["EmployeeGeneral"].EmployeeID
    if set(tables["EmployeeGeneral"].Attrition) != {"Yes", "No"}:
        raise ValueError("Unexpected Attrition labels")
    for table in ("EmployeeSurvey", "ManagerSurvey"):
        if not tables[table].EmployeeID.isin(general_ids).all():
            raise ValueError(f"Unknown employee in {table}")
    clocks = []
    for filename in ("in_time.csv", "out_time.csv"):
        wide = pd.read_csv(DATA / filename, index_col=0)
        wide.index.name = "EmployeeID"
        pd.to_datetime(wide.columns, format="%Y-%m-%d", errors="raise")
        if not wide.index.is_unique or not wide.index.isin(general_ids).all():
            raise ValueError(f"Invalid employee IDs in {filename}")
        if any("." in day for day in wide.columns):
            raise ValueError(f"Duplicate date columns in {filename}")
        audit[filename] = {"rows": len(wide), "date_columns": len(wide.columns),
                           "first_date": min(wide.columns), "last_date": max(wide.columns),
                           "nonempty": int(wide.notna().sum().sum())}
        long = wide.rename_axis(columns="WorkDate").stack().rename(filename).reset_index()
        clocks.append(long)
    pairs = clocks[0].merge(clocks[1], on=["EmployeeID", "WorkDate"],
                            how="outer", validate="one_to_one")
    start = pd.to_datetime(pairs["in_time.csv"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    end = pd.to_datetime(pairs["out_time.csv"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    seconds = (end - start).dt.total_seconds()
    day = pd.to_datetime(pairs.WorkDate)
    valid = seconds.gt(0) & start.dt.normalize().eq(day) & end.dt.normalize().eq(day)
    attendance = pairs.loc[valid, ["EmployeeID", "WorkDate"]].copy()
    attendance["WorkSeconds"] = seconds.loc[valid].astype("int64")
    tables["AttendanceDay"] = attendance
    audit["attendance"] = {"any_punch": len(pairs), "valid_pairs": int(valid.sum()),
                           "unpaired": int(pairs[["in_time.csv", "out_time.csv"]].isna().any(axis=1).sum()),
                           "rejected_with_both": int((~valid & pairs[["in_time.csv", "out_time.csv"]].notna().all(axis=1)).sum())}
    dictionary = pd.read_excel(DATA / "data_dictionary.xlsx")
    fields = set().union(*(set(tables[name].columns) for name in SOURCES))
    audit["dictionary"] = {"rows": len(dictionary),
                           "dictionary_only": sorted(set(dictionary.Variable.dropna()) - fields),
                           "csv_only": sorted(fields - set(dictionary.Variable.dropna()))}
    return tables, audit


def integrate_sql(tables, server, driver):
    import pyodbc

    database = "HRAttritionAnalytics"
    connection = f"DRIVER={{{driver}}};SERVER={server};Trusted_Connection=yes;TrustServerCertificate=yes;"
    with pyodbc.connect(connection + "DATABASE=master;", autocommit=True, timeout=8) as master:
        master.execute(f"IF DB_ID(N'{database}') IS NULL CREATE DATABASE [{database}]")
    with pyodbc.connect(connection + f"DATABASE={database};", timeout=8) as db:
        db.execute("SET XACT_ABORT ON; SET NOCOUNT ON;")
        db.execute("""
            IF @@TRANCOUNT = 0 BEGIN TRANSACTION;
            DECLARE @status int;
            EXEC @status = sys.sp_getapplock @Resource = 'HRAttritionAnalyticsLoad',
                @LockMode = 'Exclusive', @LockOwner = 'Transaction', @LockTimeout = 15000;
            IF @status < 0 THROW 50000, 'Unable to lock project database for refresh', 1;
        """)
        for table, frame in tables.items():
            types = {}
            for column, dtype in frame.dtypes.items():
                if column == "WorkDate":
                    types[column] = "date"
                elif pd.api.types.is_integer_dtype(dtype):
                    types[column] = "int"
                elif pd.api.types.is_float_dtype(dtype):
                    types[column] = "float"
                else:
                    types[column] = "nvarchar(150)"
            fields = ", ".join(f"[{name}] {kind}" for name, kind in types.items())
            names = ", ".join(f"[{name}]" for name in types)
            key = "EmployeeID, WorkDate" if table == "AttendanceDay" else "EmployeeID"
            columns = fields.replace("[EmployeeID] int", "[EmployeeID] int NOT NULL")
            columns = columns.replace("[WorkDate] date", "[WorkDate] date NOT NULL")
            db.execute(f"IF OBJECT_ID(N'dbo.{table}', N'U') IS NULL "
                       f"CREATE TABLE dbo.{table} ({columns}, PRIMARY KEY ({key}));")
            db.execute(f"DELETE FROM dbo.{table}")
            placeholders = ", ".join("?" for _ in types)
            insert = f"INSERT dbo.{table} ({names}) VALUES ({placeholders})"
            loader = db.cursor()
            loader.fast_executemany = True
            descriptors = {"int": (pyodbc.SQL_INTEGER, 10, 0),
                           "float": (pyodbc.SQL_DOUBLE, 15, 0),
                           "date": (pyodbc.SQL_WVARCHAR, 10, 0),
                           "nvarchar(150)": (pyodbc.SQL_WVARCHAR, 150, 0)}
            loader.setinputsizes([descriptors[kind] for kind in types.values()])
            for start in range(0, len(frame), 10000):
                batch = frame.iloc[start:start + 10000]
                loader.executemany(insert, json.loads(batch.to_json(orient="values")))
            loader.close()
        db.execute("IF OBJECT_ID(N'dbo.EmployeeAnalysis', N'V') IS NULL "
                   "EXEC(N'CREATE VIEW dbo.EmployeeAnalysis AS SELECT 1 AS Stub');")
        db.execute((ROOT / "sql" / "employee_view.sql").read_text(encoding="utf-8"))
        cursor = db.execute("SELECT * FROM dbo.EmployeeAnalysis ORDER BY EmployeeID")
        columns = [column[0] for column in cursor.description]
        result = pd.DataFrame.from_records([tuple(row) for row in cursor], columns=columns)
        expected = tables["EmployeeGeneral"]
        if len(result) != len(expected) or result.EmployeeID.duplicated().any():
            raise ValueError("SQL view must return exactly one row per employee")
        if result.MatchedWorkDays.sum() != len(tables["AttendanceDay"]):
            raise ValueError("SQL view disagrees with cleaned attendance totals")
        db.commit()
    return result


def integrate_local(tables):
    daily = tables["AttendanceDay"].groupby("EmployeeID").WorkSeconds.agg(["size", "mean"])
    daily.columns = ["MatchedWorkDays", "AvgRecordedHours"]
    daily["AvgRecordedHours"] /= 3600
    result = tables["EmployeeGeneral"]
    for name in ("EmployeeSurvey", "ManagerSurvey"):
        result = result.merge(tables[name], on="EmployeeID", how="left", validate="one_to_one")
    result = result.join(daily, on="EmployeeID", validate="one_to_one")
    result["MatchedWorkDays"] = result.MatchedWorkDays.fillna(0).astype(int)
    return result.sort_values("EmployeeID").reset_index(drop=True)
