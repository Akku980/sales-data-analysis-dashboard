# Power BI Dashboard Setup Guide

## Overview

This guide walks through building the NovaMart Sales Dashboard in Power BI Desktop. The dashboard uses the cleaned CSV files as data sources.

---

## Step 1: Data Import

Open Power BI Desktop and import these CSV files from `data/cleaned/`:

1. `customers_cleaned.csv`
2. `products_cleaned.csv`
3. `orders_cleaned.csv`
4. `order_items_cleaned.csv`

And from `data/raw/`:
5. `sales_targets.csv`

**Import method:** Home > Get Data > Text/CSV

---

## Step 2: Data Model (Relationships)

Set up the following relationships in the Model view:

```
customers[customer_id]  →  orders[customer_id]       (1:N)
orders[order_id]        →  order_items[order_id]      (1:N)
products[product_id]    →  order_items[product_id]    (1:N)
```

Create a Date table:
```dax
DateTable = CALENDAR(DATE(2022,1,1), DATE(2024,12,31))
```

Add columns to the Date table:
```dax
Year = YEAR([Date])
Month = MONTH([Date])
MonthName = FORMAT([Date], "MMMM")
Quarter = "Q" & QUARTER([Date])
DayOfWeek = WEEKDAY([Date])
```

Link: `DateTable[Date] → orders[order_date]`

---

## Step 3: DAX Measures

Create a Measures table and add these:

### Core KPIs
```dax
Total Revenue = 
    CALCULATE(
        SUM(order_items[line_total]),
        orders[status] <> "Cancelled"
    )

Total Profit = 
    CALCULATE(
        SUM(order_items[profit]),
        orders[status] <> "Cancelled"
    )

Profit Margin % = 
    DIVIDE([Total Profit], [Total Revenue], 0) * 100

Total Orders = 
    CALCULATE(
        DISTINCTCOUNT(orders[order_id]),
        orders[status] <> "Cancelled"
    )

Avg Order Value = 
    DIVIDE([Total Revenue], [Total Orders], 0)

Total Customers = 
    DISTINCTCOUNT(orders[customer_id])

Units Sold = 
    CALCULATE(
        SUM(order_items[quantity]),
        orders[status] <> "Cancelled"
    )
```

### Growth Metrics
```dax
Revenue LY = 
    CALCULATE(
        [Total Revenue],
        SAMEPERIODLASTYEAR(DateTable[Date])
    )

Revenue Growth % = 
    VAR CurrentRev = [Total Revenue]
    VAR PrevRev = [Revenue LY]
    RETURN
        IF(PrevRev <> 0,
            DIVIDE(CurrentRev - PrevRev, PrevRev, 0) * 100,
            BLANK()
        )

MoM Growth % = 
    VAR CurrentMonth = [Total Revenue]
    VAR PrevMonth = CALCULATE(
        [Total Revenue],
        DATEADD(DateTable[Date], -1, MONTH)
    )
    RETURN
        IF(PrevMonth <> 0,
            DIVIDE(CurrentMonth - PrevMonth, PrevMonth, 0) * 100,
            BLANK()
        )
```

### Customer Metrics
```dax
Repeat Customer Rate = 
    VAR RepeatCustomers = 
        COUNTROWS(
            FILTER(
                SUMMARIZE(orders, orders[customer_id], "OrderCount", DISTINCTCOUNT(orders[order_id])),
                [OrderCount] > 1
            )
        )
    VAR TotalCustomers = [Total Customers]
    RETURN
        DIVIDE(RepeatCustomers, TotalCustomers, 0) * 100

Revenue Per Customer = 
    DIVIDE([Total Revenue], [Total Customers], 0)
```

### Running Totals
```dax
YTD Revenue = 
    TOTALYTD([Total Revenue], DateTable[Date])

Cumulative Revenue = 
    CALCULATE(
        [Total Revenue],
        FILTER(
            ALL(DateTable),
            DateTable[Date] <= MAX(DateTable[Date])
        )
    )
```

---

## Step 4: Dashboard Pages

### Page 1: Executive Overview
- **KPI Cards** (top row): Total Revenue, Total Profit, Profit Margin %, Total Orders, Avg Order Value
- **Line Chart**: Monthly Revenue Trend (DateTable[Month] on X, [Total Revenue] on Y)
- **Donut Chart**: Revenue by Category
- **Clustered Bar**: Quarterly comparison by year
- **Horizontal Bar**: Revenue by Sales Channel

### Page 2: Customer Analytics
- **Bar Chart**: Revenue by Customer Segment
- **Column Chart**: Revenue by Age Group (create age bins)
- **Pie Chart**: Customer Order Frequency distribution
- **Table/Matrix**: Top 10 Customers by lifetime spend
- **Donut**: Gender revenue split

### Page 3: Product Analytics
- **Grouped Bar**: Category Revenue vs Profit
- **Horizontal Bar**: Top 10 Products
- **Bar Chart**: Sub-category performance
- **KPI Cards**: Category profit margins
- **Treemap**: Product category contribution

### Page 4: Regional Analytics
- **Bar Chart**: Revenue by Region
- **Horizontal Bar**: Top States
- **Line Chart**: Monthly trend by region (multi-series)
- **Table**: City-level breakdown with conditional formatting

### Page 5: Business Insights
- **Combo Chart**: Discount impact (Revenue bars + Margin line)
- **Column Chart**: Seasonal pattern (monthly aggregate)
- **Bar Chart**: Channel performance with margin annotations
- **Text Box**: Key findings and recommendations

---

## Step 5: Formatting & Theme

Apply a consistent theme:
- Background: `#F5F7FA`
- Primary color: `#1B3A5C` (navy)
- Accent: `#2196F3` (blue)
- Success: `#4CAF50` (green)
- Warning: `#FF9800` (orange)
- Font: Segoe UI

### Slicers to add:
- Date range slicer (all pages)
- Region dropdown (all pages)
- Category dropdown (product pages)
- Customer segment (customer page)

### Tips:
- Use bookmarks for navigation between pages
- Add drill-through from category to sub-category details
- Enable tooltips showing key metrics on hover
- Use conditional formatting on tables (data bars, color scales)
- Set up cross-filtering between visuals

---

## Step 6: Export

1. Save as `Sales_Dashboard.pbix`
2. Export to PDF: File > Export > PDF
3. Take screenshots of each page for README documentation
