-- =============================================================================
-- Query 07: Month-over-Month (MoM) Sales Growth Analysis
-- Description: Uses CTEs and the LAG() window function to compare each month's
--              total sales with the previous month and calculate MoM Growth % and variance.
-- Business Concepts: CTE (Common Table Expression), Window Function (LAG), Mathematical Variance, Growth Pct
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

WITH MonthlyRevenue AS (
    SELECT 
        SUBSTR(CAST([OrderDate] AS TEXT), 1, 7) AS [Year_Month],
        ROUND(SUM([Sale Price]), 2) AS [Current_Month_Sales],
        COUNT(DISTINCT [OrderID]) AS [Current_Month_Orders]
    FROM [Table1]
    WHERE [OrderDate] IS NOT NULL
    GROUP BY SUBSTR(CAST([OrderDate] AS TEXT), 1, 7)
),
LaggedRevenue AS (
    SELECT 
        [Year_Month],
        [Current_Month_Sales],
        [Current_Month_Orders],
        LAG([Current_Month_Sales], 1) OVER (ORDER BY [Year_Month] ASC) AS [Previous_Month_Sales]
    FROM MonthlyRevenue
)
SELECT 
    [Year_Month],
    [Current_Month_Sales],
    COALESCE([Previous_Month_Sales], 0.0) AS [Previous_Month_Sales],
    ROUND([Current_Month_Sales] - COALESCE([Previous_Month_Sales], [Current_Month_Sales]), 2) AS [MoM_Sales_Change],
    CASE 
        WHEN [Previous_Month_Sales] IS NULL OR [Previous_Month_Sales] = 0 THEN 0.0
        ELSE ROUND((([Current_Month_Sales] - [Previous_Month_Sales]) / [Previous_Month_Sales]) * 100.0, 2)
    END AS [MoM_Growth_Pct]
FROM LaggedRevenue
ORDER BY [Year_Month] ASC;
