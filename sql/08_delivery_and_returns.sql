-- =============================================================================
-- Query 08: Order Status Breakdown, Return Rates & Delivery Performance
-- Description: Analyzes fulfillment status (Delivered, Returned, Pending, Cancelled),
--              calculates return rate percentage, loss due to returns, and reasons.
-- Business Concepts: CASE Expression, Conditional Aggregation, Percentage Ratios, Breakdown
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

SELECT 
    [Status],
    COUNT(DISTINCT [OrderID]) AS [Order_Count],
    ROUND(SUM([Sale Price]), 2) AS [Total_Value],
    ROUND(AVG([Sale Price]), 2) AS [Avg_Order_Value],
    ROUND(
        (COUNT(DISTINCT [OrderID]) * 100.0) / (SELECT COUNT(DISTINCT [OrderID]) FROM [Table1]), 
        2
    ) AS [Status_Percentage]
FROM [Table1]
GROUP BY [Status]
ORDER BY [Order_Count] DESC;

-- Return Reason Detailed Breakdown
SELECT 
    [Reason],
    COUNT(DISTINCT [OrderID]) AS [Returned_Order_Count],
    ROUND(SUM([Sale Price]), 2) AS [Returned_Revenue_Impact],
    ROUND(AVG([Rating]), 2) AS [Avg_Rating_For_Return]
FROM [Table1]
WHERE [Status] = 'Returned' OR [Reason] != ''
GROUP BY [Reason]
ORDER BY [Returned_Order_Count] DESC;
