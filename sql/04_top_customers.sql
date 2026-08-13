-- =============================================================================
-- Query 04: Top High-Value Customers & Customer Segmentation
-- Description: Rank top customers by lifetime spending and order frequency,
--              categorizing them into spending tiers (VIP, Gold, Silver, Bronze).
-- Business Concepts: CTE, CASE Expression, Window Function (RANK / NTILE), Aggregations
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

WITH CustomerMetrics AS (
    SELECT 
        [CustomerID],
        [Customer Gender],
        [Location],
        [Zone],
        COUNT(DISTINCT [OrderID]) AS [Order_Frequency],
        SUM([Order Quantity]) AS [Total_Items_Purchased],
        ROUND(SUM([Sale Price]), 2) AS [Lifetime_Spend],
        ROUND(AVG([Sale Price]), 2) AS [Avg_Order_Value],
        RANK() OVER (ORDER BY SUM([Sale Price]) DESC) AS [Spend_Rank]
    FROM [Table1]
    GROUP BY [CustomerID], [Customer Gender], [Location], [Zone]
)
SELECT 
    [Spend_Rank],
    [CustomerID],
    [Customer Gender],
    [Location],
    [Zone],
    [Order_Frequency],
    [Total_Items_Purchased],
    [Lifetime_Spend],
    [Avg_Order_Value],
    CASE 
        WHEN [Lifetime_Spend] >= 1000 THEN 'VIP Customer'
        WHEN [Lifetime_Spend] >= 500 THEN 'Gold Tier'
        WHEN [Lifetime_Spend] >= 250 THEN 'Silver Tier'
        ELSE 'Bronze Tier'
    END AS [Customer_Segment]
FROM CustomerMetrics
WHERE [Spend_Rank] <= 15
ORDER BY [Spend_Rank] ASC;
