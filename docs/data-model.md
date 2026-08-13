# Data Model & ER Diagram Architecture

## Overview

The **End-to-End E-Commerce ETL & Analytics Pipeline** models transactions using a **Star Schema** dimensional architecture. The core transaction dataset is ingested from raw SQL Server tables (`Ecommerce_Raw_Data`), cleaned via Python Pandas, and loaded into an analytical fact table (`Table1` / `Ecommerce_Cleaned_Data`).

---

## Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    Ecommerce_Raw_Data ||--o{ Table1 : "ETL Cleansing & Validation Transformation"
    
    Table1 {
        bigint OrderID PK "Unique Order Identifier"
        datetime2 OrderDate "Date of Order Placement"
        datetime2 DeliveryDate "Date of Order Delivery"
        bigint CustomerID FK "Customer Reference Key"
        int CustomerAge "Standardized Age (1-100)"
        string CustomerGender "Gender (M / F)"
        string Location "Customer City/Location"
        string Zone "Geographical Region/Zone"
        string DeliveryType "Fulfillment Speed (Express/Standard)"
        string ProductCategory "High-Level Product Category"
        string SubCategory "Granular Product SubCategory"
        string Product "Product Description / SKU Name"
        float UnitPrice "Price per Unit"
        float ShippingFee "Non-Negative Shipping Fee"
        int OrderQuantity "Quantity Purchased (>= 1)"
        float SalePrice "Total Order Line Sale Amount"
        string Status "Fulfillment Status (Delivered/Returned/Pending)"
        string Reason "Return/Cancellation Reason"
        float Rating "Customer Product Rating (1 - 5)"
    }

    DimCustomer ||--o{ Table1 : "1 : N Purchases"
    DimProduct ||--o{ Table1 : "1 : N Items Purchased"
    DimDate ||--o{ Table1 : "1 : N Orders Placed"
    DimLocation ||--o{ Table1 : "1 : N Deliveries"

    DimCustomer {
        bigint CustomerID PK
        int CustomerAge
        string CustomerGender
        string Location
        string Zone
    }

    DimProduct {
        string Product PK
        string ProductCategory
        string SubCategory
        float UnitPrice
    }

    DimDate {
        datetime2 OrderDate PK
        int Year
        int Month
        string MonthName
        int Quarter
        string DayOfWeek
    }

    DimLocation {
        string Location PK
        string Zone
    }
```

---

## Fact and Dimension Details

### 1. Fact Table: `Table1` / `Ecommerce_Cleaned_Data`
- **Granularity**: One row per distinct customer order (`OrderID`).
- **Primary Key**: `OrderID`
- **Business Keys**: `CustomerID`, `Product`, `OrderDate`
- **Additive Measures**: `Sale Price`, `Order Quantity`, `Shipping Fee`
- **Non-Additive / Semi-Additive Measures**: `Unit Price`, `Rating`, `Customer Age`

### 2. Conceptual Dimension Tables

| Dimension | Key Field | Attributes | Business Purpose |
| :--- | :--- | :--- | :--- |
| **`DimCustomer`** | `CustomerID` | `Customer Age`, `Customer Gender`, `Location`, `Zone` | Customer segmentation, age binning, spending tier profiling |
| **`DimProduct`** | `Product` | `Product Category`, `SubCategory`, `Unit Price` | Merchandise hierarchy analysis and top-selling product ranking |
| **`DimDate`** | `OrderDate` | Year, Month, Quarter, Day of Week, MoM Growth | Time-series analysis, seasonality trends, and MoM tracking |
| **`DimLocation`**| `Location` | `Location`, `Zone` | Regional sales performance and geographical density maps |
| **`DimFulfillment`**| `Delivery Type`| `Status`, `Reason`, `Delivery Date` | Logistics SLA tracking, return rate root-cause analysis |

---

## Data Schema & Field Definitions

| Column Name | Data Type | Nullable? | Validation Rules | Description |
| :--- | :--- | :--- | :--- | :--- |
| `OrderID` | BIGINT | No | Non-null, numeric, deduplicated | Unique order transaction identifier |
| `OrderDate` | DATETIME2 | No | Valid date format | Date when order was placed |
| `Delivery Date` | DATETIME2 | Yes | Valid date format | Date when order was delivered |
| `CustomerID` | BIGINT | No | Non-null, numeric | Unique customer account identifier |
| `Customer Age` | FLOAT/INT | Yes | Bounded [1, 100], null if invalid | Age of the customer |
| `Customer Gender`| NVARCHAR | Yes | Upper case, allowed: 'M', 'F' | Customer gender |
| `Location` | NVARCHAR | Yes | Title case formatted | Customer city / location |
| `Zone` | NVARCHAR | Yes | Title case formatted | Geographical sales zone |
| `Delivery Type` | NVARCHAR | Yes | Title case formatted | Fulfillment option (Express / Standard) |
| `Product Category`| NVARCHAR | Yes | Cleaned string | Top-level product category |
| `SubCategory` | NVARCHAR | Yes | Cleaned string | Sub-level product category |
| `Product` | NVARCHAR | Yes | Trimmed text | Product SKU name / title |
| `Unit Price` | FLOAT | No | Non-null numeric | Price per unit item |
| `Shipping Fee` | FLOAT | No | Non-negative (`>= 0`) | Shipping and delivery fee charged |
| `Order Quantity` | FLOAT/INT | No | Positive integer (`>= 1`) | Units purchased in order |
| `Sale Price` | FLOAT | No | Non-null numeric | Net total order sale price |
| `Status` | NVARCHAR | Yes | Title case (Delivered, Returned, Pending) | Current order status |
| `Reason` | NVARCHAR | Yes | Default empty string | Return or cancellation feedback |
| `Rating` | FLOAT | No | Bounded [1.0, 5.0] | Customer satisfaction rating score |
