-- =============================================================================
-- Query 01: Overall Executive KPIs & Performance Summary
-- Description: Calculates core business KPIs including Total Sales, Total Orders,
--              Total Units Sold, Average Order Value (AOV), Total Shipping Fees,
--              and Average Customer Rating across cleaned transaction data.
-- Business Concepts: Aggregations (SUM, COUNT, AVG, DISTINCTCOUNT), Column Alias
-- Table: Table1 / Ecommerce_Cleaned_Data
-- =============================================================================

SELECT 
    ROUND(SUM([Sale Price]), 2) AS [Total_Sales],
    COUNT(DISTINCT [OrderID]) AS [Total_Orders],
    COUNT(DISTINCT [CustomerID]) AS [Total_Customers],
    SUM([Order Quantity]) AS [Total_Units_Sold],
    ROUND(AVG([Sale Price]), 2) AS [Average_Order_Value],
    ROUND(SUM([Shipping Fee]), 2) AS [Total_Shipping_Fees],
    ROUND(AVG([Rating]), 2) AS [Average_Customer_Rating]
FROM [Table1];
