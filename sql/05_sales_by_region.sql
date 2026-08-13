-- =============================================================================
-- Query 05: Regional Sales Performance & Geographical Distribution
-- Description: Aggregates sales volume, total orders, average order value, and revenue
--              percentage by Location and Zone.
-- Business Concepts: GROUP BY, Aggregations, Percentage Calculation, Multi-level Sorting
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

SELECT 
    [Zone],
    [Location],
    COUNT(DISTINCT [OrderID]) AS [Total_Orders],
    COUNT(DISTINCT [CustomerID]) AS [Unique_Customers],
    SUM([Order Quantity]) AS [Units_Sold],
    ROUND(SUM([Sale Price]), 2) AS [Regional_Sales],
    ROUND(AVG([Sale Price]), 2) AS [Avg_Order_Value],
    ROUND(
        (SUM([Sale Price]) * 100.0) / (SELECT SUM([Sale Price]) FROM [Table1]), 
        2
    ) AS [Zone_Contribution_Pct]
FROM [Table1]
GROUP BY [Zone], [Location]
ORDER BY [Regional_Sales] DESC;
