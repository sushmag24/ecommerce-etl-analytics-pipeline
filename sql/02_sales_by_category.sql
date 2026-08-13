-- =============================================================================
-- Query 02: Sales and Order Quantity by Category and SubCategory
-- Description: Analyzes revenue, order volume, total units sold, and average rating
--              grouped by Product Category and SubCategory. Also computes percentage
--              share of total revenue per category.
-- Business Concepts: GROUP BY, Aggregations, Percentage Share, ORDER BY
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

SELECT 
    [Product Category],
    [SubCategory],
    COUNT(DISTINCT [OrderID]) AS [Order_Count],
    SUM([Order Quantity]) AS [Units_Sold],
    ROUND(SUM([Sale Price]), 2) AS [Category_Sales],
    ROUND(AVG([Sale Price]), 2) AS [Avg_Item_Sale_Price],
    ROUND(AVG([Rating]), 2) AS [Avg_Rating],
    ROUND(
        (SUM([Sale Price]) * 100.0) / (SELECT SUM([Sale Price]) FROM [Table1]), 
        2
    ) AS [Revenue_Share_Pct]
FROM [Table1]
GROUP BY [Product Category], [SubCategory]
ORDER BY [Category_Sales] DESC;
