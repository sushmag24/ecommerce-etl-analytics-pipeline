-- =============================================================================
-- E-COMMERCE SALES ANALYTICS MASTER SCRIPT
-- Project: End-to-End E-Commerce ETL & Analytics Pipeline
-- Table: Table1 / Ecommerce_Cleaned_Data
-- Description: Comprehensive suite of 9 SQL analytics queries demonstrating JOINs,
--              GROUP BY aggregations, CASE expressions, CTEs, and Window Functions.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. OVERALL EXECUTIVE KPIS & PERFORMANCE SUMMARY
-- -----------------------------------------------------------------------------
SELECT 
    ROUND(SUM([Sale Price]), 2) AS [Total_Sales],
    COUNT(DISTINCT [OrderID]) AS [Total_Orders],
    COUNT(DISTINCT [CustomerID]) AS [Total_Customers],
    SUM([Order Quantity]) AS [Total_Units_Sold],
    ROUND(AVG([Sale Price]), 2) AS [Average_Order_Value],
    ROUND(SUM([Shipping Fee]), 2) AS [Total_Shipping_Fees],
    ROUND(AVG([Rating]), 2) AS [Average_Customer_Rating]
FROM [Table1];

-- -----------------------------------------------------------------------------
-- 2. SALES AND UNITS SOLD BY CATEGORY AND SUBCATEGORY
-- -----------------------------------------------------------------------------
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

-- -----------------------------------------------------------------------------
-- 3. TOP 10 BEST-SELLING PRODUCTS BY REVENUE (WINDOW FUNCTION: DENSE_RANK)
-- -----------------------------------------------------------------------------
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

-- -----------------------------------------------------------------------------
-- 4. TOP HIGH-VALUE CUSTOMERS & SEGMENTATION (WINDOW FUNCTION & CASE)
-- -----------------------------------------------------------------------------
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

-- -----------------------------------------------------------------------------
-- 5. REGIONAL SALES PERFORMANCE & GEOGRAPHICAL CONTRIBUTION
-- -----------------------------------------------------------------------------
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

-- -----------------------------------------------------------------------------
-- 6. MONTHLY SALES & ORDER VOLUME TREND
-- -----------------------------------------------------------------------------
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

-- -----------------------------------------------------------------------------
-- 7. MONTH-OVER-MONTH (MoM) SALES GROWTH (CTE & LAG WINDOW FUNCTION)
-- -----------------------------------------------------------------------------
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

-- -----------------------------------------------------------------------------
-- 8. ORDER STATUS BREAKDOWN & RETURN REASON ANALYSIS
-- -----------------------------------------------------------------------------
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

-- -----------------------------------------------------------------------------
-- 9. CUSTOMER DEMOGRAPHICS ANALYSIS (AGE GROUPS & GENDER)
-- -----------------------------------------------------------------------------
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
