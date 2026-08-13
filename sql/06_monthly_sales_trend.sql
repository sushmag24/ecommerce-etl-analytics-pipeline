-- =============================================================================
-- Query 06: Monthly Sales & Order Volume Trend
-- Description: Groups sales and order metrics by Year-Month to analyze sales velocity,
--              seasonal patterns, and order quantity dynamics over time.
-- Business Concepts: Date Functions, Date Formatting, Aggregations, Temporal Trend
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

SELECT 
    SUBSTR(CAST([OrderDate] AS TEXT), 1, 7) AS [Year_Month],
    COUNT(DISTINCT [OrderID]) AS [Monthly_Orders],
    COUNT(DISTINCT [CustomerID]) AS [Active_Customers],
    SUM([Order Quantity]) AS [Units_Sold],
    ROUND(SUM([Sale Price]), 2) AS [Monthly_Sales],
    ROUND(AVG([Sale Price]), 2) AS [Avg_Order_Value]
FROM [Table1]
WHERE [OrderDate] IS NOT NULL
GROUP BY SUBSTR(CAST([OrderDate] AS TEXT), 1, 7)
ORDER BY [Year_Month] ASC;
