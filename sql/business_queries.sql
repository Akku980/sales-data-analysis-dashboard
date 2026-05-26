-- ============================================================
-- NovaMart Sales Analysis - Business Queries
-- ============================================================
-- Core business queries for sales analytics dashboard.
-- These queries are designed for PostgreSQL but can be adapted 
-- for other databases with minor syntax changes.
-- ============================================================


-- ─────────────────────────────────────────────────────────────
-- 1. TOTAL REVENUE, PROFIT & KEY METRICS
-- Quick snapshot of overall business performance
-- ─────────────────────────────────────────────────────────────
SELECT
    COUNT(DISTINCT o.order_id)                              AS total_orders,
    COUNT(DISTINCT o.customer_id)                           AS unique_customers,
    ROUND(SUM(oi.line_total), 2)                            AS total_revenue,
    ROUND(SUM(oi.profit), 2)                                AS total_profit,
    ROUND(SUM(oi.profit) / NULLIF(SUM(oi.line_total), 0) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(o.order_total), 2)                            AS avg_order_value,
    ROUND(SUM(oi.line_total) / COUNT(DISTINCT o.order_id), 2)  AS revenue_per_order
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled');


-- ─────────────────────────────────────────────────────────────
-- 2. MONTHLY REVENUE TREND
-- Shows revenue trajectory over time
-- ─────────────────────────────────────────────────────────────
SELECT
    DATE_TRUNC('month', o.order_date)::DATE  AS month,
    COUNT(DISTINCT o.order_id)               AS orders,
    ROUND(SUM(oi.line_total), 2)             AS revenue,
    ROUND(SUM(oi.profit), 2)                 AS profit
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY DATE_TRUNC('month', o.order_date)
ORDER BY month;


-- ─────────────────────────────────────────────────────────────
-- 3. MONTHLY SALES GROWTH (MoM %)
-- Calculates month-over-month revenue growth rate
-- ─────────────────────────────────────────────────────────────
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
    ROUND(LAG(revenue) OVER (ORDER BY month), 2) AS prev_month_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY month))
        / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100
    , 2) AS mom_growth_pct
FROM monthly_rev
ORDER BY month;


-- ─────────────────────────────────────────────────────────────
-- 4. QUARTERLY REVENUE COMPARISON (YoY)
-- Compare same quarters across years
-- ─────────────────────────────────────────────────────────────
SELECT
    EXTRACT(YEAR FROM o.order_date)    AS year,
    EXTRACT(QUARTER FROM o.order_date) AS quarter,
    ROUND(SUM(oi.line_total), 2)       AS revenue,
    COUNT(DISTINCT o.order_id)         AS orders
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY EXTRACT(YEAR FROM o.order_date), EXTRACT(QUARTER FROM o.order_date)
ORDER BY year, quarter;


-- ─────────────────────────────────────────────────────────────
-- 5. TOP 15 PRODUCTS BY REVENUE
-- Identifies best-selling products
-- ─────────────────────────────────────────────────────────────
SELECT
    p.product_id,
    p.product_name,
    c.category_name,
    c.sub_category,
    SUM(oi.quantity)                  AS units_sold,
    ROUND(SUM(oi.line_total), 2)     AS total_revenue,
    ROUND(SUM(oi.profit), 2)         AS total_profit,
    ROUND(AVG(oi.unit_price), 2)     AS avg_selling_price
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN categories c ON c.category_id = p.category_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY p.product_id, p.product_name, c.category_name, c.sub_category
ORDER BY total_revenue DESC
LIMIT 15;


-- ─────────────────────────────────────────────────────────────
-- 6. WORST 10 PRODUCTS BY PROFITABILITY
-- Products with lowest or negative profit margins
-- ─────────────────────────────────────────────────────────────
SELECT
    p.product_id,
    p.product_name,
    c.category_name,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.profit), 2) AS profit,
    ROUND(SUM(oi.profit) / NULLIF(SUM(oi.line_total), 0) * 100, 2) AS margin_pct
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN categories c ON c.category_id = p.category_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY p.product_id, p.product_name, c.category_name
HAVING SUM(oi.quantity) >= 10  -- filter out low-volume items
ORDER BY margin_pct ASC
LIMIT 10;


-- ─────────────────────────────────────────────────────────────
-- 7. REVENUE BY CATEGORY & SUB-CATEGORY
-- Breakdown of performance across product categories
-- ─────────────────────────────────────────────────────────────
SELECT
    c.category_name,
    c.sub_category,
    COUNT(DISTINCT oi.order_item_id) AS items_sold,
    ROUND(SUM(oi.line_total), 2)    AS revenue,
    ROUND(SUM(oi.profit), 2)        AS profit,
    ROUND(SUM(oi.profit) / NULLIF(SUM(oi.line_total), 0) * 100, 2) AS margin_pct
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN categories c ON c.category_id = p.category_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY c.category_name, c.sub_category
ORDER BY c.category_name, revenue DESC;


-- ─────────────────────────────────────────────────────────────
-- 8. CATEGORY REVENUE CONTRIBUTION %
-- Each category's share of total revenue
-- ─────────────────────────────────────────────────────────────
WITH total AS (
    SELECT SUM(oi.line_total) AS grand_total
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status NOT IN ('Cancelled')
)
SELECT
    c.category_name,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.line_total) / t.grand_total * 100, 2) AS pct_of_total
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN categories c ON c.category_id = p.category_id
JOIN orders o ON o.order_id = oi.order_id
CROSS JOIN total t
WHERE o.status NOT IN ('Cancelled')
GROUP BY c.category_name, t.grand_total
ORDER BY revenue DESC;


-- ─────────────────────────────────────────────────────────────
-- 9. REGIONAL SALES PERFORMANCE
-- Sales metrics broken down by region
-- ─────────────────────────────────────────────────────────────
SELECT
    r.region_name,
    COUNT(DISTINCT o.order_id)       AS total_orders,
    COUNT(DISTINCT o.customer_id)    AS unique_customers,
    ROUND(SUM(oi.line_total), 2)     AS revenue,
    ROUND(SUM(oi.profit), 2)        AS profit,
    ROUND(AVG(o.order_total), 2)     AS avg_order_value
FROM orders o
JOIN customers cu ON cu.customer_id = o.customer_id
JOIN regions r ON r.region_id = cu.region_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY r.region_name
ORDER BY revenue DESC;


-- ─────────────────────────────────────────────────────────────
-- 10. TOP 10 STATES BY REVENUE
-- State-level sales breakdown
-- ─────────────────────────────────────────────────────────────
SELECT
    r.state,
    r.region_name,
    COUNT(DISTINCT o.order_id)   AS orders,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.profit), 2)    AS profit
FROM orders o
JOIN customers cu ON cu.customer_id = o.customer_id
JOIN regions r ON r.region_id = cu.region_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY r.state, r.region_name
ORDER BY revenue DESC
LIMIT 10;


-- ─────────────────────────────────────────────────────────────
-- 11. SALES BY CITY (Top 15)
-- City-level performance for regional drill-down
-- ─────────────────────────────────────────────────────────────
SELECT
    r.city,
    r.state,
    r.region_name,
    COUNT(DISTINCT o.order_id)   AS orders,
    ROUND(SUM(oi.line_total), 2) AS revenue
FROM orders o
JOIN customers cu ON cu.customer_id = o.customer_id
JOIN regions r ON r.region_id = cu.region_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY r.city, r.state, r.region_name
ORDER BY revenue DESC
LIMIT 15;


-- ─────────────────────────────────────────────────────────────
-- 12. CUSTOMER SEGMENTATION ANALYSIS
-- Revenue and order metrics by customer segment
-- ─────────────────────────────────────────────────────────────
SELECT
    cu.segment,
    COUNT(DISTINCT cu.customer_id) AS customers,
    COUNT(DISTINCT o.order_id)     AS total_orders,
    ROUND(SUM(oi.line_total), 2)   AS revenue,
    ROUND(AVG(o.order_total), 2)   AS avg_order_value,
    ROUND(SUM(oi.line_total) / COUNT(DISTINCT cu.customer_id), 2) AS revenue_per_customer
FROM customers cu
JOIN orders o ON o.customer_id = cu.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY cu.segment
ORDER BY revenue DESC;


-- ─────────────────────────────────────────────────────────────
-- 13. TOP 20 CUSTOMERS BY LIFETIME VALUE
-- Highest-spending customers
-- ─────────────────────────────────────────────────────────────
SELECT
    cu.customer_id,
    cu.first_name || ' ' || cu.last_name AS customer_name,
    cu.segment,
    r.region_name,
    COUNT(DISTINCT o.order_id)   AS total_orders,
    ROUND(SUM(oi.line_total), 2) AS lifetime_value,
    MIN(o.order_date)            AS first_order,
    MAX(o.order_date)            AS last_order,
    MAX(o.order_date) - MIN(o.order_date) AS customer_tenure_days
FROM customers cu
JOIN orders o ON o.customer_id = cu.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN regions r ON r.region_id = cu.region_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY cu.customer_id, cu.first_name, cu.last_name, cu.segment, r.region_name
ORDER BY lifetime_value DESC
LIMIT 20;


-- ─────────────────────────────────────────────────────────────
-- 14. REPEAT vs ONE-TIME CUSTOMERS
-- Understanding customer retention
-- ─────────────────────────────────────────────────────────────
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM orders
    WHERE status NOT IN ('Cancelled')
    GROUP BY customer_id
)
SELECT
    CASE 
        WHEN order_count = 1 THEN 'One-Time'
        WHEN order_count BETWEEN 2 AND 3 THEN 'Occasional (2-3)'
        WHEN order_count BETWEEN 4 AND 6 THEN 'Regular (4-6)'
        WHEN order_count BETWEEN 7 AND 10 THEN 'Frequent (7-10)'
        ELSE 'VIP (10+)'
    END AS customer_type,
    COUNT(*) AS customer_count,
    ROUND(AVG(order_count), 1) AS avg_orders
FROM customer_orders
GROUP BY 
    CASE 
        WHEN order_count = 1 THEN 'One-Time'
        WHEN order_count BETWEEN 2 AND 3 THEN 'Occasional (2-3)'
        WHEN order_count BETWEEN 4 AND 6 THEN 'Regular (4-6)'
        WHEN order_count BETWEEN 7 AND 10 THEN 'Frequent (7-10)'
        ELSE 'VIP (10+)'
    END
ORDER BY avg_orders;


-- ─────────────────────────────────────────────────────────────
-- 15. DISCOUNT IMPACT ON REVENUE & PROFIT
-- Analyzing whether discounts are helping or hurting
-- ─────────────────────────────────────────────────────────────
SELECT
    CASE 
        WHEN oi.discount_pct = 0 THEN 'No Discount'
        WHEN oi.discount_pct <= 10 THEN '1-10%'
        WHEN oi.discount_pct <= 20 THEN '11-20%'
        ELSE '21%+'
    END AS discount_tier,
    COUNT(*) AS items,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.profit), 2)     AS profit,
    ROUND(SUM(oi.discount_amount), 2) AS total_discount_given,
    ROUND(AVG(oi.profit / NULLIF(oi.line_total, 0)) * 100, 2) AS avg_margin_pct
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY 
    CASE 
        WHEN oi.discount_pct = 0 THEN 'No Discount'
        WHEN oi.discount_pct <= 10 THEN '1-10%'
        WHEN oi.discount_pct <= 20 THEN '11-20%'
        ELSE '21%+'
    END
ORDER BY discount_tier;


-- ─────────────────────────────────────────────────────────────
-- 16. SALES CHANNEL PERFORMANCE
-- Online vs In-Store vs other channels
-- ─────────────────────────────────────────────────────────────
SELECT
    o.sales_channel,
    COUNT(DISTINCT o.order_id)   AS orders,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.profit), 2)    AS profit,
    ROUND(AVG(o.order_total), 2) AS avg_order_value,
    ROUND(SUM(oi.profit) / NULLIF(SUM(oi.line_total), 0) * 100, 2) AS margin_pct
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY o.sales_channel
ORDER BY revenue DESC;


-- ─────────────────────────────────────────────────────────────
-- 17. SEASONAL TRENDS - REVENUE BY MONTH
-- Identifying seasonal patterns across all years
-- ─────────────────────────────────────────────────────────────
SELECT
    EXTRACT(MONTH FROM o.order_date) AS month_num,
    TO_CHAR(o.order_date, 'Month')   AS month_name,
    ROUND(SUM(oi.line_total), 2)     AS total_revenue,
    ROUND(AVG(oi.line_total), 2)     AS avg_item_revenue,
    COUNT(DISTINCT o.order_id)       AS total_orders
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY EXTRACT(MONTH FROM o.order_date), TO_CHAR(o.order_date, 'Month')
ORDER BY month_num;


-- ─────────────────────────────────────────────────────────────
-- 18. DAY OF WEEK ANALYSIS
-- Which days generate the most sales
-- ─────────────────────────────────────────────────────────────
SELECT
    EXTRACT(DOW FROM o.order_date) AS day_num,
    TO_CHAR(o.order_date, 'Day')   AS day_name,
    COUNT(DISTINCT o.order_id)     AS orders,
    ROUND(SUM(oi.line_total), 2)   AS revenue,
    ROUND(AVG(o.order_total), 2)   AS avg_order_value
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY EXTRACT(DOW FROM o.order_date), TO_CHAR(o.order_date, 'Day')
ORDER BY day_num;


-- ─────────────────────────────────────────────────────────────
-- 19. ORDER STATUS DISTRIBUTION
-- Tracking fulfillment metrics
-- ─────────────────────────────────────────────────────────────
SELECT
    status,
    COUNT(*) AS order_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) AS pct_of_total,
    ROUND(SUM(order_total), 2) AS total_value
FROM orders
GROUP BY status
ORDER BY order_count DESC;


-- ─────────────────────────────────────────────────────────────
-- 20. PAYMENT METHOD BREAKDOWN
-- Which payment methods are most popular
-- ─────────────────────────────────────────────────────────────
SELECT
    o.payment_method,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(AVG(o.order_total), 2) AS avg_order_value
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY o.payment_method
ORDER BY revenue DESC;


-- ─────────────────────────────────────────────────────────────
-- 21. CUSTOMER DEMOGRAPHICS - AGE GROUP ANALYSIS
-- Revenue patterns by customer age group
-- ─────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN cu.age < 25 THEN '18-24'
        WHEN cu.age < 35 THEN '25-34'
        WHEN cu.age < 45 THEN '35-44'
        WHEN cu.age < 55 THEN '45-54'
        WHEN cu.age < 65 THEN '55-64'
        ELSE '65+'
    END AS age_group,
    COUNT(DISTINCT cu.customer_id)  AS customers,
    COUNT(DISTINCT o.order_id)      AS orders,
    ROUND(SUM(oi.line_total), 2)    AS revenue,
    ROUND(SUM(oi.line_total) / COUNT(DISTINCT cu.customer_id), 2) AS rev_per_customer
FROM customers cu
JOIN orders o ON o.customer_id = cu.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY 
    CASE
        WHEN cu.age < 25 THEN '18-24'
        WHEN cu.age < 35 THEN '25-34'
        WHEN cu.age < 45 THEN '35-44'
        WHEN cu.age < 55 THEN '45-54'
        WHEN cu.age < 65 THEN '55-64'
        ELSE '65+'
    END
ORDER BY age_group;


-- ─────────────────────────────────────────────────────────────
-- 22. GENDER-BASED PURCHASING PATTERNS
-- ─────────────────────────────────────────────────────────────
SELECT
    cu.gender,
    COUNT(DISTINCT cu.customer_id) AS customers,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(AVG(o.order_total), 2) AS avg_order_value
FROM customers cu
JOIN orders o ON o.customer_id = cu.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY cu.gender;


-- ─────────────────────────────────────────────────────────────
-- 23. ACTUAL vs TARGET SALES BY REGION
-- Comparing actual sales against monthly targets
-- ─────────────────────────────────────────────────────────────
WITH actual_sales AS (
    SELECT
        r.region_name,
        EXTRACT(YEAR FROM o.order_date)::INT  AS year,
        EXTRACT(MONTH FROM o.order_date)::INT AS month,
        SUM(oi.line_total) AS actual_revenue
    FROM orders o
    JOIN customers cu ON cu.customer_id = o.customer_id
    JOIN regions r ON r.region_id = cu.region_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY r.region_name, EXTRACT(YEAR FROM o.order_date), EXTRACT(MONTH FROM o.order_date)
)
SELECT
    a.region_name,
    a.year,
    a.month,
    ROUND(a.actual_revenue, 2) AS actual,
    ROUND(st.sales_target, 2)  AS target,
    ROUND(a.actual_revenue - st.sales_target, 2) AS variance,
    ROUND((a.actual_revenue / NULLIF(st.sales_target, 0) - 1) * 100, 2) AS variance_pct
FROM actual_sales a
JOIN sales_targets st ON st.region_name = a.region_name
                      AND st.year = a.year
                      AND st.month = a.month
ORDER BY a.year, a.month, a.region_name;
