-- =============================================================================
-- Query 09: Customer Demographics Analysis (Age Groups & Gender)
-- Description: Segments customers into standardized age brackets (18-25, 26-35, 36-50, 51+)
--              and evaluates total spending, order count, and product rating by age group and gender.
-- Business Concepts: CASE Expression for Binning, Demographic Segmentation, Aggregations
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

WITH CustomerDemographicBins AS (
    SELECT 
        [CustomerID],
        [OrderID],
        [Sale Price],
        [Rating],
        [Customer Gender],
        CASE 
            WHEN [Customer Age] BETWEEN 18 AND 25 THEN '18-25 (Gen Z)'
            WHEN [Customer Age] BETWEEN 26 AND 35 THEN '26-35 (Millennial)'
            WHEN [Customer Age] BETWEEN 36 AND 50 THEN '36-50 (Gen X)'
            WHEN [Customer Age] > 50 THEN '51+ (Senior)'
            ELSE 'Unspecified / Unknown'
        END AS [Age_Group]
    FROM [Table1]
)
SELECT 
    [Age_Group],
    [Customer Gender],
    COUNT(DISTINCT [CustomerID]) AS [Unique_Customers],
    COUNT(DISTINCT [OrderID]) AS [Total_Orders],
    ROUND(SUM([Sale Price]), 2) AS [Total_Sales],
    ROUND(AVG([Sale Price]), 2) AS [Avg_Order_Value],
    ROUND(AVG([Rating]), 2) AS [Avg_Satisfaction_Rating]
FROM CustomerDemographicBins
GROUP BY [Age_Group], [Customer Gender]
ORDER BY [Age_Group] ASC, [Total_Sales] DESC;
