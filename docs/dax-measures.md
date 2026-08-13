# Power BI DAX Measures & Analytics Reference

## Overview
This document contains production-ready **DAX (Data Analysis Expressions)** measures formatted specifically for the Power BI report model (`Table1` / Cleaned Sales Data). These measures populate the visual cards, KPI blocks, charts, and matrices in `Ecommerce Sales Report.pbix`.

---

## Core KPI Measures

### 1. Total Sales Revenue
Calculates total gross sales revenue across all completed and valid order transactions.
```dax
Total Sales = 
SUM(Table1[Sale Price])
```

### 2. Total Orders
Counts unique completed orders, excluding duplicate records.
```dax
Total Orders = 
DISTINCTCOUNT(Table1[OrderID])
```

### 3. Total Customers
Counts unique customers who placed at least one order.
```dax
Total Customers = 
DISTINCTCOUNT(Table1[CustomerID])
```

### 4. Average Order Value (AOV)
Measures the average revenue generated per transaction.
```dax
Average Order Value = 
DIVIDE(
    [Total Sales],
    [Total Orders],
    0
)
```

### 5. Total Units Sold
Sum of all product items ordered across transactions.
```dax
Total Units Sold = 
SUM(Table1[Order Quantity])
```

### 6. Total Shipping Fee
Sum of shipping charges collected.
```dax
Total Shipping Fee = 
SUM(Table1[Shipping Fee])
```

### 7. Average Customer Rating
Computes average customer rating score (scale 1.0 to 5.0).
```dax
Average Rating = 
AVERAGE(Table1[Rating])
```

---

## Order Status & Fulfillment Measures

### 8. Delivered Orders Count
Counts total orders successfully delivered.
```dax
Delivered Orders = 
CALCULATE(
    [Total Orders],
    Table1[Status] = "Delivered"
)
```

### 9. Returned Orders Count
Counts total orders marked as returned by customers.
```dax
Returned Orders = 
CALCULATE(
    [Total Orders],
    Table1[Status] = "Returned"
)
```

### 10. Return Rate Percentage
Evaluates return percentage to monitor logistics and product quality issues.
```dax
Return Rate % = 
DIVIDE(
    [Returned Orders],
    [Total Orders],
    0
) * 100
```

### 11. Returned Sales Value Impact
Calculates revenue lost or refunded due to customer returns.
```dax
Returned Revenue Impact = 
CALCULATE(
    [Total Sales],
    Table1[Status] = "Returned"
)
```

---

## Time Intelligence & Growth Measures

### 12. Prior Month Sales (PM Sales)
Retrieves sales revenue from the previous calendar month.
```dax
PM Sales = 
CALCULATE(
    [Total Sales],
    PREVIOUSMONTH(Table1[OrderDate])
)
```

### 13. Month-over-Month (MoM) Sales Growth Amount
Computes numerical dollar variance compared to previous month.
```dax
Sales MoM Change = 
[Total Sales] - [PM Sales]
```

### 14. Month-over-Month (MoM) Sales Growth Percentage
Percentage growth or decline relative to previous month.
```dax
Sales MoM Growth % = 
VAR PreviousMonthSales = [PM Sales]
RETURN
IF(
    ISBLANK(PreviousMonthSales) || PreviousMonthSales = 0,
    0,
    DIVIDE([Total Sales] - PreviousMonthSales, PreviousMonthSales, 0) * 100
)
```

---

## Customer & Product Segmentation Measures

### 15. Average Sales Per Customer
Evaluates customer lifetime value / average customer spend.
```dax
Avg Sales Per Customer = 
DIVIDE(
    [Total Sales],
    [Total Customers],
    0
)
```

### 16. Top Category Revenue Contribution %
Calculates percentage contribution of a specific category against overall sales.
```dax
Category Contribution % = 
DIVIDE(
    [Total Sales],
    CALCULATE([Total Sales], ALL(Table1[Product Category])),
    0
) * 100
```
