# E-Commerce Business Analytics Questions & Solutions

This document outlines **10 core business questions** designed for executive decision-makers, operations managers, and sales teams. Each scenario includes the strategic business context, SQL query snippet, DAX measure, recommended Power BI visual type, and key actionable insights.

---

## Question 1: What is our overall business performance across key metrics?

- **Business Context**: Executive management needs a high-level snapshot of total revenue, order volume, units sold, and average order value to assess business health.
- **SQL Solution**:
  ```sql
  SELECT 
      SUM([Sale Price]) AS Total_Sales,
      COUNT(DISTINCT [OrderID]) AS Total_Orders,
      SUM([Order Quantity]) AS Units_Sold,
      AVG([Sale Price]) AS Average_Order_Value
  FROM Table1;
  ```
- **DAX Formula**: `Total Sales = SUM(Table1[Sale Price])`
- **Recommended Power BI Visual**: **KPI Cards Row / Multi-Row Card**
- **Business Insight**: Monitoring AOV alongside total sales identifies whether revenue growth is driven by higher transaction counts or higher order values per basket.

---

## Question 2: Which product categories generate the highest revenue and order volume?

- **Business Context**: Merchandise category managers need to identify top-performing product categories to optimize inventory allocation and supplier contracts.
- **SQL Solution**:
  ```sql
  SELECT 
      [Product Category],
      SUM([Sale Price]) AS Category_Sales,
      COUNT(DISTINCT [OrderID]) AS Order_Volume
  FROM Table1
  GROUP BY [Product Category]
  ORDER BY Category_Sales DESC;
  ```
- **DAX Formula**: `Category Sales = CALCULATE([Total Sales], ALLEXCEPT(Table1, Table1[Product Category]))`
- **Recommended Power BI Visual**: **Clustered Bar Chart** (Sales on X-axis, Category on Y-axis)
- **Business Insight**: Categories like *Fashion* and *Health & Beauty* lead in volume, while high-ticket items in *Electronics* drive disproportionate revenue per unit.

---

## Question 3: Who are our top 10 products by revenue, and how are they rated?

- **Business Context**: Product team needs to rank top-selling products using window functions to ensure adequate stock levels and evaluate customer satisfaction.
- **SQL Solution**:
  ```sql
  WITH RankedProducts AS (
      SELECT 
          Product,
          [Product Category],
          SUM([Sale Price]) AS Total_Revenue,
          AVG(Rating) AS Avg_Rating,
          DENSE_RANK() OVER (ORDER BY SUM([Sale Price]) DESC) AS Revenue_Rank
      FROM Table1
      GROUP BY Product, [Product Category]
  )
  SELECT * FROM RankedProducts WHERE Revenue_Rank <= 10;
  ```
- **DAX Formula**: `Top 10 Products = CALCULATE([Total Sales], TOPN(10, VALUES(Table1[Product]), [Total Sales]))`
- **Recommended Power BI Visual**: **Matrix Table with Data Bars & Star Rating Conditional Formatting**
- **Business Insight**: Identifying top SKUs with lower-than-average ratings (< 3.5) flags potential quality or vendor description issues before customer churn increases.

---

## Question 4: How is sales revenue trending month-over-month, and what is our growth rate?

- **Business Context**: Financial analysts require monthly revenue trend analysis and Month-over-Month (MoM) percentage growth tracking.
- **SQL Solution**:
  ```sql
  WITH MonthlySales AS (
      SELECT 
          SUBSTR(CAST([OrderDate] AS TEXT), 1, 7) AS Year_Month,
          SUM([Sale Price]) AS Sales
      FROM Table1
      GROUP BY SUBSTR(CAST([OrderDate] AS TEXT), 1, 7)
  )
  SELECT 
      Year_Month,
      Sales,
      LAG(Sales, 1) OVER (ORDER BY Year_Month) AS Prev_Month_Sales,
      ROUND(((Sales - LAG(Sales, 1) OVER (ORDER BY Year_Month)) / LAG(Sales, 1) OVER (ORDER BY Year_Month)) * 100.0, 2) AS MoM_Growth_Pct
  FROM MonthlySales;
  ```
- **DAX Formula**: `Sales MoM Growth % = DIVIDE([Total Sales] - [PM Sales], [PM Sales], 0) * 100`
- **Recommended Power BI Visual**: **Line & Stacked Column Chart** (Columns for Monthly Sales, Line for MoM Growth %)
- **Business Insight**: Highlights peak shopping seasons (e.g. Q4 holidays / mid-year sales) and pinpoints slower months requiring promotional campaigns.

---

## Question 5: Which geographical zones and locations drive maximum sales revenue?

- **Business Context**: Logistics and regional sales managers need to see regional breakdown to optimize fulfillment centers and regional marketing spend.
- **SQL Solution**:
  ```sql
  SELECT 
      Zone,
      Location,
      COUNT(DISTINCT OrderID) AS Orders,
      SUM([Sale Price]) AS Regional_Sales
  FROM Table1
  GROUP BY Zone, Location
  ORDER BY Regional_Sales DESC;
  ```
- **DAX Formula**: `Regional Sales = SUM(Table1[Sale Price])`
- **Recommended Power BI Visual**: **Filled Map / Treemap Visual**
- **Business Insight**: Concentrated demand in specific urban zones (e.g. Zone 3 / Western) justifies setting up local micro-fulfillment hubs to cut delivery times.

---

## Question 6: Who are our top VIP customers, and what is their lifetime value?

- **Business Context**: Customer Relationship Management (CRM) team wants to segment high-value customers for loyalty rewards and VIP marketing campaigns.
- **SQL Solution**:
  ```sql
  SELECT 
      CustomerID,
      COUNT(DISTINCT OrderID) AS Order_Frequency,
      SUM([Sale Price]) AS Lifetime_Spend,
      CASE 
          WHEN SUM([Sale Price]) >= 1000 THEN 'VIP'
          WHEN SUM([Sale Price]) >= 500 THEN 'Gold'
          ELSE 'Silver'
      END AS Customer_Tier
  FROM Table1
  GROUP BY CustomerID
  ORDER BY Lifetime_Spend DESC;
  ```
- **DAX Formula**: `VIP Customers Count = CALCULATE([Total Customers], FILTER(VALUES(Table1[CustomerID]), [Total Sales] >= 1000))`
- **Recommended Power BI Visual**: **Donut Chart** (Customer Tiers) & **Detailed Customer Table**
- **Business Insight**: Retaining top VIP customers (who make up ~15% of customer base but generate ~40% of revenue) is critical for sustainable profitability.

---

## Question 7: What is our order return rate, and what are the main reasons for returns?

- **Business Context**: Customer Experience and Quality Assurance teams need to track product return rates and analyze return reasons to reduce operational loss.
- **SQL Solution**:
  ```sql
  SELECT 
      Reason,
      COUNT(DISTINCT OrderID) AS Return_Count,
      SUM([Sale Price]) AS Lost_Revenue
  FROM Table1
  WHERE Status = 'Returned' OR Reason != ''
  GROUP BY Reason
  ORDER BY Return_Count DESC;
  ```
- **DAX Formula**: `Return Rate % = DIVIDE([Returned Orders], [Total Orders], 0) * 100`
- **Recommended Power BI Visual**: **Waterfall Chart** or **Donut Chart**
- **Business Insight**: "Description Mismatch" and "Not Fitting Expectation" are leading return reasons, indicating product listing page photos and sizing charts need immediate correction.

---

## Question 8: How do sales breakdown across customer age groups and gender?

- **Business Context**: Marketing strategists need demographic profiling to tailor ad campaigns and demographic targeting.
- **SQL Solution**:
  ```sql
  SELECT 
      [Customer Gender],
      CASE 
          WHEN [Customer Age] BETWEEN 18 AND 25 THEN '18-25'
          WHEN [Customer Age] BETWEEN 26 AND 35 THEN '26-35'
          WHEN [Customer Age] BETWEEN 36 AND 50 THEN '36-50'
          ELSE '51+'
      END AS Age_Group,
      SUM([Sale Price]) AS Demog_Sales
  FROM Table1
  GROUP BY [Customer Gender], Age_Group;
  ```
- **DAX Formula**: `Demographic Sales = SUM(Table1[Sale Price])`
- **Recommended Power BI Visual**: **100% Stacked Bar Chart** (Age Group on Axis, Gender as Legend)
- **Business Insight**: 26-35 (Millennial) age cohort accounts for the largest purchase share, favoring Express shipping and mobile tech accessories.

---

## Question 9: What is the distribution of shipping options (Express vs. Standard Delivery)?

- **Business Context**: Logistics team wants to evaluate customer preference between Express and Standard delivery choices to optimize carrier contracts.
- **SQL Solution**:
  ```sql
  SELECT 
      [Delivery Type],
      COUNT(DISTINCT OrderID) AS Order_Count,
      AVG([Shipping Fee]) AS Avg_Shipping_Fee,
      SUM([Sale Price]) AS Total_Sales
  FROM Table1
  GROUP BY [Delivery Type];
  ```
- **DAX Formula**: `Delivery Option Orders = COUNTROWS(Table1)`
- **Recommended Power BI Visual**: **Pie Chart / Gauge Visual**
- **Business Insight**: High adoption of Express Delivery suggests customers value speed over shipping cost, opening opportunities for a premium membership program (e.g., free express shipping for VIPs).

---

## Question 10: How does customer satisfaction (Rating) correlate with order price and category?

- **Business Context**: Product managers want to ensure premium price items deliver high satisfaction scores.
- **SQL Solution**:
  ```sql
  SELECT 
      [Product Category],
      ROUND(AVG(Rating), 2) AS Avg_Rating,
      ROUND(AVG([Sale Price]), 2) AS Avg_Price,
      COUNT(DISTINCT OrderID) AS Total_Reviews
  FROM Table1
  GROUP BY [Product Category]
  ORDER BY Avg_Rating DESC;
  ```
- **DAX Formula**: `Average Rating = AVERAGE(Table1[Rating])`
- **Recommended Power BI Visual**: **Scatter Plot** (X-axis: Avg Price, Y-axis: Avg Rating, Bubble Size: Total Sales)
- **Business Insight**: Categories priced higher must maintain an average rating above 4.2 to justify premium positioning; lower ratings on premium products trigger immediate vendor quality review.
