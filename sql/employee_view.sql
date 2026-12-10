ALTER VIEW dbo.EmployeeAnalysis AS
WITH WorkHours AS (
    SELECT EmployeeID,
           COUNT(*) AS MatchedWorkDays,
           AVG(CAST(WorkSeconds AS float)) / 3600.0 AS AvgRecordedHours
    FROM dbo.AttendanceDay
    GROUP BY EmployeeID
)
SELECT g.*,
       e.EnvironmentSatisfaction, e.JobSatisfaction, e.WorkLifeBalance,
       m.JobInvolvement, m.PerformanceRating,
       COALESCE(a.MatchedWorkDays, 0) AS MatchedWorkDays, a.AvgRecordedHours
FROM dbo.EmployeeGeneral AS g
LEFT JOIN dbo.EmployeeSurvey AS e ON e.EmployeeID = g.EmployeeID
LEFT JOIN dbo.ManagerSurvey AS m ON m.EmployeeID = g.EmployeeID
LEFT JOIN WorkHours AS a ON a.EmployeeID = g.EmployeeID;
