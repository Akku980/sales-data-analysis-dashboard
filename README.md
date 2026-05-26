# Sales Data Analysis Dashboard (SQL + Power BI)

![SQL](https://img.shields.io/badge/SQL-PostgreSQL-336791?style=flat-square&logo=postgresql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Dataset](https://img.shields.io/badge/Dataset-104K%2B%20rows-green?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

---

## Project Overview

End-to-end sales analytics project for **NovaMart**, a fictional multi-channel retail company operating across the United States. The project covers the full analytics pipeline — from raw data generation and cleaning through SQL analysis to interactive dashboard visualization.

**Analyzed large-scale sales data using SQL to extract key business insights including revenue trends, customer segmentation, and top-performing products. Built an interactive Power BI dashboard to visualize KPIs, customer behavior, and regional sales performance.**

---

## Business Problem

NovaMart's leadership team needs visibility into sales performance across regions, product categories, and customer segments. They want answers to:

- Which products and categories drive the most revenue and profit?
- How are sales trending over time? Is there seasonality?
- Who are our best customers and what segments should we focus on?
- Which regions are underperforming and where should we invest?
- Are our discounting strategies helping or hurting margins?
- What does customer retention look like?

---

## Objectives

1. Build a normalized relational database schema for sales data
2. Clean and validate a 100K+ row dataset
3. Write comprehensive SQL queries for business analysis
4. Create an interactive dashboard with actionable KPIs
5. Deliver data-driven recommendations for the business

---

## Dataset Description

| Table | Rows | Description |
|-------|------|-------------|
| customers | 8,000 | Customer demographics and registration info |
| products | 296 | Product catalog across 5 categories, 22 sub-categories |
| orders | 46,000 | Order records (Jan 2022 - Dec 2024) |
| order_items | 104,016 | Individual line items per order |
| sales_targets | 144 | Monthly revenue targets by region |

**Key characteristics:**
- 3 years of transaction history
- 4 sales channels (Online, In-Store, Phone, Marketplace)
- 4 US regions (West, East, South, Central)
- Customer segments: Consumer, Corporate, Small Business, Home Office
- Realistic data quality issues (missing values, duplicates) handled in cleaning

See [docs/data_dictionary.md](docs/data_dictionary.md) for full field-level documentation.

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| **PostgreSQL** | Database and SQL analysis |
| **Power BI** | Interactive dashboard & visualization |
| **Python** | Data generation, cleaning, exploratory analysis |
| **pandas / matplotlib** | Data processing and chart generation |
| **Git / GitHub** | Version control |

---

## Database Schema

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   regions    │     │  categories  │     │   products   │
│──────────────│     │──────────────│     │──────────────│
│ region_id PK │     │ category_id  │     │ product_id PK│
│ region_name  │     │ category_name│     │ product_name │
│ state        │     │ sub_category │     │ category_id FK
│ city         │     └──────────────┘     │ unit_price   │
└──────┬───────┘                          │ unit_cost    │
       │                                  │ brand        │
       │ 1:N                              └──────┬───────┘
       │                                         │ 1:N
┌──────┴───────┐     ┌──────────────┐     ┌──────┴───────┐
│  customers   │     │    orders    │     │ order_items  │
│──────────────│     │──────────────│     │──────────────│
│ customer_id  │────>│ customer_id  │     │ order_item_id│
│ first_name   │ 1:N │ order_id PK  │────>│ order_id  FK │
│ segment      │     │ order_date   │ 1:N │ product_id FK│
│ region_id FK │     │ status       │     │ quantity     │
│ age, gender  │     │ sales_channel│     │ line_total   │
└──────────────┘     │ order_total  │     │ profit       │
                     └──────────────┘     └──────────────┘
```

Full schema definition: [sql/schema.sql](sql/schema.sql)

---

## SQL Analysis Summary

Wrote **46 business-focused SQL queries** organized into two files:

### Business Queries ([sql/business_queries.sql](sql/business_queries.sql))
- Total revenue, profit, and key metric calculations
- Monthly/quarterly revenue trends with MoM growth
- Top and worst performing products
- Category revenue contribution analysis
- Regional and state-level sales breakdown
- Customer segmentation and demographics
- Discount impact analysis
- Sales channel performance
- Seasonal trend identification
- Payment method and order status analytics
- Actual vs. target sales comparison

### Advanced Analysis ([sql/advanced_analysis.sql](sql/advanced_analysis.sql))
- **RFM Analysis** — Customer scoring by Recency, Frequency, Monetary value
- **Customer Lifetime Value** estimation
- **Cohort Analysis** — Monthly retention tracking
- **Running Totals** — Cumulative and YTD revenue
- **Window Functions** — Product rankings within categories, moving averages
- **Pareto Analysis** — 80/20 rule verification for products
- **Churn Risk** — Customer activity segmentation
- **Cross-category buying** patterns
- **Brand performance** comparison
- **Profitability matrix** — Category × Region

---

## Key Business Insights

| Insight | Finding |
|---------|---------|
| Total Revenue | $48.8M across 3 years |
| Profit Margin | 20.2% overall |
| Top Category | Electronics (highest revenue) |
| Best Region | West (led by California) |
| Seasonal Peak | November-December (+35-50% above average) |
| Repeat Customers | ~65% of active customers made 2+ purchases |
| Discount Risk | Discounts >20% erode margins with limited volume gain |
| Growth Rate | ~12% year-over-year revenue growth |
| Highest AOV | Phone channel (corporate bulk orders) |
| Churn Signal | ~15% of customers inactive for 365+ days |

See the full report: [docs/business_insights.md](docs/business_insights.md)

---

## Dashboard Preview

### Executive Overview
![Executive Overview](images/dashboard_preview.png)

### Customer Analytics
![Customer Analytics](images/customer_analysis.png)

### Product Analytics
![Product Analytics](images/product_analysis.png)

### Regional Performance
![Regional Analytics](images/regional_analysis.png)

### Business Insights
![Business Insights](images/business_insights.png)

---

## KPIs Tracked

- **Revenue Metrics:** Total Revenue, Revenue Growth (MoM/YoY), Revenue per Customer
- **Profitability:** Gross Profit, Profit Margin %, Margin by Category
- **Customer Metrics:** Total Customers, Repeat Rate, Customer Lifetime Value, RFM Segments
- **Order Metrics:** Total Orders, Average Order Value, Units Sold, Return Rate
- **Regional:** Revenue by Region/State/City, Target vs Actual
- **Product:** Category Contribution %, Top/Bottom Products, Sub-category Performance

---

## Folder Structure

```
sales-data-analysis-dashboard/
│
├── data/
│   ├── raw/                    # Original generated datasets
│   │   ├── customers.csv
│   │   ├── products.csv
│   │   ├── orders.csv
│   │   ├── order_items.csv
│   │   └── sales_targets.csv
│   └── cleaned/                # Post-cleaning datasets
│       ├── customers_cleaned.csv
│       ├── products_cleaned.csv
│       ├── orders_cleaned.csv
│       └── order_items_cleaned.csv
│
├── sql/
│   ├── schema.sql              # Database schema definition
│   ├── create_tables.sql       # Table creation & data loading
│   ├── business_queries.sql    # 23 core business queries
│   └── advanced_analysis.sql   # 23 advanced analytical queries
│
├── powerbi/
│   └── powerbi_setup_guide.md  # Dashboard build instructions + DAX
│
├── notebooks/
│   └── data_cleaning.ipynb     # Data cleaning & EDA notebook
│
├── scripts/
│   ├── generate_dataset.py     # Synthetic data generator
│   ├── data_cleaning.py        # Cleaning pipeline
│   └── generate_dashboard_previews.py  # Chart generation
│
├── images/
│   ├── dashboard_preview.png   # Executive overview
│   ├── customer_analysis.png   # Customer analytics
│   ├── product_analysis.png    # Product analytics
│   ├── regional_analysis.png   # Regional performance
│   └── business_insights.png   # Insights & recommendations
│
├── docs/
│   ├── data_dictionary.md      # Full field-level documentation
│   └── business_insights.md    # Analysis findings & recommendations
│
├── README.md
├── requirements.txt
├── LICENSE
└── .gitignore
```

---

## How to Run

### Prerequisites
- Python 3.10+
- PostgreSQL 14+ (for SQL queries)
- Power BI Desktop (for dashboard)

### Setup

```bash
# Clone the repository
git clone https://github.com/Akku980/sales-data-analysis-dashboard.git
cd sales-data-analysis-dashboard

# Install Python dependencies
pip install -r requirements.txt

# Generate the dataset (optional - data is included)
python scripts/generate_dataset.py

# Run data cleaning
python scripts/data_cleaning.py

# Generate dashboard preview images
python scripts/generate_dashboard_previews.py
```

### Database Setup (PostgreSQL)

```bash
# Create database
createdb novamart

# Load schema
psql -d novamart -f sql/schema.sql

# Load data from cleaned CSVs
psql -d novamart -f sql/create_tables.sql

# Run analysis queries
psql -d novamart -f sql/business_queries.sql
psql -d novamart -f sql/advanced_analysis.sql
```

### Power BI

1. Open Power BI Desktop
2. Follow [powerbi/powerbi_setup_guide.md](powerbi/powerbi_setup_guide.md)
3. Import CSVs from `data/cleaned/`
4. Build relationships and DAX measures as documented

---

## SQL Examples

### Monthly Revenue with Growth Rate
```sql
WITH monthly_rev AS (
    SELECT
        DATE_TRUNC('month', o.order_date)::DATE AS month,
        SUM(oi.line_total) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY DATE_TRUNC('month', o.order_date)
)
SELECT
    month,
    ROUND(revenue, 2) AS revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY month))
        / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100
    , 2) AS mom_growth_pct
FROM monthly_rev
ORDER BY month;
```

### RFM Customer Segmentation
```sql
WITH rfm_base AS (
    SELECT
        o.customer_id,
        MAX(o.order_date) AS last_order_date,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(oi.line_total) AS monetary
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY o.customer_id
),
rfm_scored AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY last_order_date DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
)
SELECT *,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
        ELSE 'Needs Attention'
    END AS segment
FROM rfm_scored;
```

---

## Dashboard Features

- **5 interactive pages** covering executive, customer, product, regional, and insights views
- **Date range slicer** for flexible time period analysis
- **Region & category filters** across all pages
- **DAX measures** for KPIs, growth rates, running totals, and YTD calculations
- **Cross-filtering** between visuals for drill-down exploration
- **Professional color theme** with consistent visual hierarchy

---

## Future Improvements

- [ ] Add predictive sales forecasting using Prophet or ARIMA
- [ ] Build a customer churn prediction model
- [ ] Integrate real-time data refresh via SQL Server or Azure
- [ ] Add market basket analysis for product bundling recommendations
- [ ] Implement automated email reporting for monthly KPIs
- [ ] Add geographic heatmap using Mapbox or ArcGIS integration

---

## Learnings

- Designed a normalized star-schema database optimized for analytical queries
- Applied window functions (RANK, LAG, NTILE, running totals) for complex business analysis
- Implemented RFM segmentation and cohort analysis using CTEs
- Built interactive dashboards with meaningful KPIs and cross-filtering
- Handled real-world data quality issues: missing values, duplicates, data validation
- Connected SQL analysis outputs to visual storytelling through dashboard design

---

## Resume Impact Statements

> "Analyzed 104K+ sales records across 3 years using SQL, identifying $48.8M in revenue trends, seasonal patterns, and customer segments that informed strategic recommendations"

> "Designed normalized PostgreSQL schema and wrote 46 analytical queries including RFM segmentation, cohort analysis, and YoY growth calculations using CTEs and window functions"

> "Built interactive Power BI dashboard with 5 pages tracking 15+ KPIs, enabling drill-down analysis by region, category, and customer segment"

> "Identified that deep discounting (>20%) reduced profit margins by 8-12 percentage points without proportional volume gains, recommending a cap at 15%"

---

## Contact

Built by **Aakash** — feel free to reach out for questions or collaboration.

---

*This is a portfolio project. NovaMart is a fictional company and all data is synthetically generated.*
