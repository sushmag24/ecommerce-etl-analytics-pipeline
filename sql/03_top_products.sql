-- =============================================================================
-- Query 03: Top 10 Best-Selling Products by Revenue
-- Description: Identifies the top 10 products based on total sales revenue using
--              window functions (DENSE_RANK) and aggregated order quantities.
-- Business Concepts: CTE (Common Table Expression), Window Functions (DENSE_RANK / ROW_NUMBER), GROUP BY
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

WITH ProductPerformance AS (
    SELECT 
        [Product Category],
        [SubCategory],
        [Product],
        COUNT(DISTINCT [OrderID]) AS [Total_Orders],
        SUM([Order Quantity]) AS [Total_Units_Sold],
        ROUND(SUM([Sale Price]), 2) AS [Total_Revenue],
        ROUND(AVG([Rating]), 2) AS [Average_Rating],
        DENSE_RANK() OVER (ORDER BY SUM([Sale Price]) DESC) AS [Revenue_Rank]
    FROM [Table1]
    GROUP BY [Product Category], [SubCategory], [Product]
)
SELECT 
    [Revenue_Rank],
    [Product],
    [Product Category],
    [SubCategory],
    [Total_Orders],
    [Total_Units_Sold],
    [Total_Revenue],
    [Average_Rating]
FROM ProductPerformance
WHERE [Revenue_Rank] <= 10
ORDER BY [Revenue_Rank] ASC;
