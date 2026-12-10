USE HRAttritionAnalytics;

-- KPI ở cấp nhân viên, theo nhãn trong dữ liệu.
SELECT COUNT(*) AS Employees,
       SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Leavers,
       AVG(CASE WHEN Attrition = 'Yes' THEN 1.0 ELSE 0.0 END) AS AttritionRate
FROM dbo.EmployeeAnalysis;

SELECT Department, BusinessTravel, COUNT(*) AS Employees,
       SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Leavers,
       AVG(CASE WHEN Attrition = 'Yes' THEN 1.0 ELSE 0.0 END) AS AttritionRate
FROM dbo.EmployeeAnalysis
GROUP BY Department, BusinessTravel
ORDER BY AttritionRate DESC, Employees DESC;

WITH Tenure AS (
    SELECT CASE WHEN YearsAtCompany IS NULL THEN 'Missing'
                WHEN YearsAtCompany <= 1 THEN '0-1'
                WHEN YearsAtCompany <= 4 THEN '2-4'
                WHEN YearsAtCompany <= 9 THEN '5-9' ELSE '10+' END AS TenureBand,
           Attrition, JobSatisfaction
    FROM dbo.EmployeeAnalysis
)
SELECT TenureBand, JobSatisfaction, COUNT(*) AS Employees,
       AVG(CASE WHEN Attrition = 'Yes' THEN 1.0 ELSE 0.0 END) AS AttritionRate
FROM Tenure
GROUP BY TenureBand, JobSatisfaction
ORDER BY TenureBand, JobSatisfaction;

SELECT Attrition, COUNT(AvgRecordedHours) AS EmployeesWithClockData,
       SUM(MatchedWorkDays) AS MatchedWorkDays,
       AVG(AvgRecordedHours) AS MeanEmployeeRecordedHours
FROM dbo.EmployeeAnalysis
GROUP BY Attrition;
