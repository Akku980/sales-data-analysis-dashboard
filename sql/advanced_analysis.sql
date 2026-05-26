-- ============================================================
-- NovaMart Sales Analysis - Advanced Queries
-- ============================================================
-- Complex analytical queries using CTEs, window functions,
-- running totals, cohort analysis, and RFM segmentation.
-- ============================================================


-- ─────────────────────────────────────────────────────────────
-- 24. RFM ANALYSIS (Recency, Frequency, Monetary)
-- Customer segmentation based on purchasing behavior
-- ─────────────────────────────────────────────────────────────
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
    SELECT
        customer_id,
        -- recency: days since last order (lower = better)
        DATE '2024-12-31' - last_order_date AS recency_days,
        frequency,
        ROUND(monetary, 2) AS monetary,
        NTILE(5) OVER (ORDER BY (DATE '2024-12-31' - last_order_date) DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary,
    r_score, f_score, m_score,
    (r_score + f_score + m_score) AS rfm_total,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
        WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost'
        ELSE 'Needs Attention'
    END AS rfm_segment
FROM rfm_scored
ORDER BY rfm_total DESC;


-- ─────────────────────────────────────────────────────────────
-- 25. RFM SEGMENT SUMMARY
-- Aggregated view of RFM segments
-- ─────────────────────────────────────────────────────────────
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
    SELECT
        customer_id,
        NTILE(5) OVER (ORDER BY (DATE '2024-12-31' - last_order_date) DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score,
        frequency,
        monetary
    FROM rfm_base
),
rfm_segmented AS (
    SELECT
        *,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
            WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
            WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost'
            ELSE 'Needs Attention'
        END AS rfm_segment
    FROM rfm_scored
)
SELECT
    rfm_segment,
    COUNT(*) AS customers,
    ROUND(AVG(frequency), 1) AS avg_frequency,
    ROUND(AVG(monetary), 2) AS avg_monetary,
    ROUND(SUM(monetary), 2) AS total_revenue
FROM rfm_segmented
GROUP BY rfm_segment
ORDER BY total_revenue DESC;


-- ─────────────────────────────────────────────────────────────
-- 26. CUSTOMER LIFETIME VALUE (CLV) ESTIMATION
-- Simple CLV based on historical spending and tenure
-- ─────────────────────────────────────────────────────────────
WITH customer_metrics AS (
    SELECT
        o.customer_id,
        cu.segment,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(oi.line_total) AS total_spend,
        MIN(o.order_date) AS first_order,
        MAX(o.order_date) AS last_order,
        -- tenure in months
        EXTRACT(EPOCH FROM (MAX(o.order_date) - MIN(o.order_date))) / (30.44 * 86400) AS tenure_months
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN customers cu ON cu.customer_id = o.customer_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY o.customer_id, cu.segment
)
SELECT
    customer_id,
    segment,
    total_orders,
    ROUND(total_spend, 2) AS total_spend,
    ROUND(tenure_months, 1) AS tenure_months,
    ROUND(total_spend / NULLIF(tenure_months, 0), 2) AS monthly_value,
    -- projected 12-month CLV
    ROUND(
        (total_spend / NULLIF(tenure_months, 0)) * 12
    , 2) AS projected_annual_clv
FROM customer_metrics
WHERE tenure_months > 1  -- exclude brand new customers
ORDER BY projected_annual_clv DESC
LIMIT 25;


-- ─────────────────────────────────────────────────────────────
-- 27. COHORT ANALYSIS - Monthly Retention
-- Tracks how cohorts (by first purchase month) retain
-- ─────────────────────────────────────────────────────────────
WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date))::DATE AS cohort_month
    FROM orders
    WHERE status NOT IN ('Cancelled')
    GROUP BY customer_id
),
monthly_activity AS (
    SELECT
        o.customer_id,
        DATE_TRUNC('month', o.order_date)::DATE AS activity_month
    FROM orders o
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY o.customer_id, DATE_TRUNC('month', o.order_date)
)
SELECT
    fp.cohort_month,
    -- months since cohort start
    EXTRACT(YEAR FROM ma.activity_month) * 12 + EXTRACT(MONTH FROM ma.activity_month)
    - (EXTRACT(YEAR FROM fp.cohort_month) * 12 + EXTRACT(MONTH FROM fp.cohort_month)) AS month_offset,
    COUNT(DISTINCT ma.customer_id) AS active_customers
FROM first_purchase fp
JOIN monthly_activity ma ON ma.customer_id = fp.customer_id
WHERE fp.cohort_month >= '2022-01-01'
GROUP BY fp.cohort_month, month_offset
HAVING month_offset <= 12  -- first year retention
ORDER BY fp.cohort_month, month_offset;


-- ─────────────────────────────────────────────────────────────
-- 28. RUNNING TOTAL OF REVENUE
-- Cumulative revenue over time (useful for targets)
-- ─────────────────────────────────────────────────────────────
SELECT
    DATE_TRUNC('month', o.order_date)::DATE AS month,
    ROUND(SUM(oi.line_total), 2) AS monthly_revenue,
    ROUND(
        SUM(SUM(oi.line_total)) OVER (ORDER BY DATE_TRUNC('month', o.order_date))
    , 2) AS cumulative_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY DATE_TRUNC('month', o.order_date)
ORDER BY month;


-- ─────────────────────────────────────────────────────────────
-- 29. RUNNING TOTAL BY YEAR (resets each year)
-- Useful for tracking YTD progress
-- ─────────────────────────────────────────────────────────────
SELECT
    EXTRACT(YEAR FROM o.order_date)::INT AS year,
    DATE_TRUNC('month', o.order_date)::DATE AS month,
    ROUND(SUM(oi.line_total), 2) AS monthly_revenue,
    ROUND(
        SUM(SUM(oi.line_total)) OVER (
            PARTITION BY EXTRACT(YEAR FROM o.order_date)
            ORDER BY DATE_TRUNC('month', o.order_date)
        )
    , 2) AS ytd_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY EXTRACT(YEAR FROM o.order_date), DATE_TRUNC('month', o.order_date)
ORDER BY year, month;


-- ─────────────────────────────────────────────────────────────
-- 30. PRODUCT RANKING BY CATEGORY (Window Function)
-- Rank products within their category by revenue
-- ─────────────────────────────────────────────────────────────
WITH product_revenue AS (
    SELECT
        p.product_id,
        p.product_name,
        c.category_name,
        c.sub_category,
        SUM(oi.line_total) AS revenue,
        SUM(oi.profit) AS profit
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    JOIN categories c ON c.category_id = p.category_id
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY p.product_id, p.product_name, c.category_name, c.sub_category
)
SELECT
    category_name,
    sub_category,
    product_name,
    ROUND(revenue, 2) AS revenue,
    ROUND(profit, 2) AS profit,
    RANK() OVER (PARTITION BY category_name ORDER BY revenue DESC) AS rank_in_category,
    ROUND(revenue / SUM(revenue) OVER (PARTITION BY category_name) * 100, 2) AS pct_of_category
FROM product_revenue
ORDER BY category_name, rank_in_category;


-- ─────────────────────────────────────────────────────────────
-- 31. MOVING AVERAGE - 3 Month Revenue
-- Smoothed trend line for revenue
-- ─────────────────────────────────────────────────────────────
WITH monthly AS (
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
    ROUND(AVG(revenue) OVER (
        ORDER BY month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) AS moving_avg_3m,
    ROUND(AVG(revenue) OVER (
        ORDER BY month
        ROWS BETWEEN 5 PRECEDING AND CURRENT ROW
    ), 2) AS moving_avg_6m
FROM monthly
ORDER BY month;


-- ─────────────────────────────────────────────────────────────
-- 32. YEAR-OVER-YEAR GROWTH BY CATEGORY
-- Compare each category's performance across years
-- ─────────────────────────────────────────────────────────────
WITH yearly_cat AS (
    SELECT
        c.category_name,
        EXTRACT(YEAR FROM o.order_date)::INT AS year,
        SUM(oi.line_total) AS revenue
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    JOIN categories c ON c.category_id = p.category_id
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY c.category_name, EXTRACT(YEAR FROM o.order_date)
)
SELECT
    category_name,
    year,
    ROUND(revenue, 2) AS revenue,
    ROUND(LAG(revenue) OVER (PARTITION BY category_name ORDER BY year), 2) AS prev_year,
    ROUND(
        (revenue - LAG(revenue) OVER (PARTITION BY category_name ORDER BY year))
        / NULLIF(LAG(revenue) OVER (PARTITION BY category_name ORDER BY year), 0) * 100
    , 2) AS yoy_growth_pct
FROM yearly_cat
ORDER BY category_name, year;


-- ─────────────────────────────────────────────────────────────
-- 33. BASKET ANALYSIS - Avg Items per Order
-- Understanding order composition
-- ─────────────────────────────────────────────────────────────
WITH order_composition AS (
    SELECT
        oi.order_id,
        COUNT(*) AS items_in_order,
        COUNT(DISTINCT p.category_id) AS categories_in_order,
        SUM(oi.line_total) AS order_revenue
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY oi.order_id
)
SELECT
    items_in_order,
    COUNT(*) AS order_count,
    ROUND(AVG(order_revenue), 2) AS avg_revenue,
    ROUND(AVG(categories_in_order), 1) AS avg_categories
FROM order_composition
GROUP BY items_in_order
ORDER BY items_in_order;


-- ─────────────────────────────────────────────────────────────
-- 34. RETURN RATE ANALYSIS
-- Which categories/products get returned most
-- ─────────────────────────────────────────────────────────────
WITH return_stats AS (
    SELECT
        c.category_name,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COUNT(DISTINCT CASE WHEN o.status = 'Returned' THEN o.order_id END) AS returned_orders
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN products p ON p.product_id = oi.product_id
    JOIN categories c ON c.category_id = p.category_id
    GROUP BY c.category_name
)
SELECT
    category_name,
    total_orders,
    returned_orders,
    ROUND(returned_orders * 100.0 / NULLIF(total_orders, 0), 2) AS return_rate_pct
FROM return_stats
ORDER BY return_rate_pct DESC;


-- ─────────────────────────────────────────────────────────────
-- 35. REVENUE PERCENTILE DISTRIBUTION
-- Understanding revenue distribution across orders
-- ─────────────────────────────────────────────────────────────
SELECT
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY order_total) AS p25,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY order_total) AS median,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY order_total) AS p75,
    PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY order_total) AS p90,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY order_total) AS p95,
    PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY order_total) AS p99
FROM orders
WHERE status NOT IN ('Cancelled');


-- ─────────────────────────────────────────────────────────────
-- 36. FIRST PURCHASE LAG - Days from Registration to First Order
-- How quickly do new customers make their first purchase?
-- ─────────────────────────────────────────────────────────────
WITH first_orders AS (
    SELECT
        o.customer_id,
        cu.registration_date,
        cu.segment,
        MIN(o.order_date) AS first_order_date,
        MIN(o.order_date) - cu.registration_date AS days_to_first_order
    FROM orders o
    JOIN customers cu ON cu.customer_id = o.customer_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY o.customer_id, cu.registration_date, cu.segment
)
SELECT
    segment,
    COUNT(*) AS customers,
    ROUND(AVG(days_to_first_order), 1) AS avg_days_to_first_order,
    MIN(days_to_first_order) AS min_days,
    MAX(days_to_first_order) AS max_days,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY days_to_first_order) AS median_days
FROM first_orders
GROUP BY segment
ORDER BY avg_days_to_first_order;


-- ─────────────────────────────────────────────────────────────
-- 37. SHIPPING METHOD EFFICIENCY
-- Revenue and avg delivery implications by shipping method
-- ─────────────────────────────────────────────────────────────
SELECT
    o.shipping_method,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(o.shipping_cost), 2) AS total_shipping_revenue,
    ROUND(AVG(o.shipping_cost), 2) AS avg_shipping_cost,
    ROUND(SUM(oi.line_total), 2) AS product_revenue,
    ROUND(SUM(o.shipping_cost) / NULLIF(SUM(oi.line_total), 0) * 100, 2) AS shipping_pct_of_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY o.shipping_method
ORDER BY orders DESC;


-- ─────────────────────────────────────────────────────────────
-- 38. PARETO ANALYSIS - 80/20 Rule for Products
-- Do 20% of products generate 80% of revenue?
-- ─────────────────────────────────────────────────────────────
WITH product_rev AS (
    SELECT
        p.product_id,
        p.product_name,
        SUM(oi.line_total) AS revenue
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY p.product_id, p.product_name
),
ranked AS (
    SELECT
        product_id,
        product_name,
        revenue,
        SUM(revenue) OVER (ORDER BY revenue DESC) AS cumulative_revenue,
        SUM(revenue) OVER () AS total_revenue,
        ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rank,
        COUNT(*) OVER () AS total_products
    FROM product_rev
)
SELECT
    rank,
    product_name,
    ROUND(revenue, 2) AS revenue,
    ROUND(cumulative_revenue / total_revenue * 100, 2) AS cumulative_pct,
    ROUND(rank * 100.0 / total_products, 2) AS product_percentile
FROM ranked
WHERE rank <= 60  -- show top ~20%
ORDER BY rank;


-- ─────────────────────────────────────────────────────────────
-- 39. NEW vs RETURNING CUSTOMER REVENUE (Monthly)
-- Split revenue between new and returning customers each month
-- ─────────────────────────────────────────────────────────────
WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date))::DATE AS first_month
    FROM orders
    WHERE status NOT IN ('Cancelled')
    GROUP BY customer_id
),
monthly_rev AS (
    SELECT
        DATE_TRUNC('month', o.order_date)::DATE AS month,
        o.customer_id,
        SUM(oi.line_total) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY DATE_TRUNC('month', o.order_date), o.customer_id
)
SELECT
    mr.month,
    ROUND(SUM(CASE WHEN fp.first_month = mr.month THEN mr.revenue ELSE 0 END), 2) AS new_customer_revenue,
    ROUND(SUM(CASE WHEN fp.first_month < mr.month THEN mr.revenue ELSE 0 END), 2) AS returning_customer_revenue,
    COUNT(DISTINCT CASE WHEN fp.first_month = mr.month THEN mr.customer_id END) AS new_customers,
    COUNT(DISTINCT CASE WHEN fp.first_month < mr.month THEN mr.customer_id END) AS returning_customers
FROM monthly_rev mr
JOIN first_purchase fp ON fp.customer_id = mr.customer_id
GROUP BY mr.month
ORDER BY mr.month;


-- ─────────────────────────────────────────────────────────────
-- 40. CROSS-CATEGORY BUYING PATTERNS
-- How many categories does each customer buy from?
-- ─────────────────────────────────────────────────────────────
WITH customer_categories AS (
    SELECT
        o.customer_id,
        COUNT(DISTINCT c.category_name) AS categories_purchased,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(oi.line_total) AS total_revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN products p ON p.product_id = oi.product_id
    JOIN categories c ON c.category_id = p.category_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY o.customer_id
)
SELECT
    categories_purchased,
    COUNT(*) AS customer_count,
    ROUND(AVG(total_orders), 1) AS avg_orders,
    ROUND(AVG(total_revenue), 2) AS avg_revenue,
    ROUND(SUM(total_revenue), 2) AS total_revenue
FROM customer_categories
GROUP BY categories_purchased
ORDER BY categories_purchased;


-- ─────────────────────────────────────────────────────────────
-- 41. ROLLING 12-MONTH REVENUE PER CUSTOMER
-- Tracks average revenue per active customer over time
-- ─────────────────────────────────────────────────────────────
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', o.order_date)::DATE AS month,
        COUNT(DISTINCT o.customer_id) AS active_customers,
        SUM(oi.line_total) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY DATE_TRUNC('month', o.order_date)
)
SELECT
    month,
    active_customers,
    ROUND(revenue, 2) AS monthly_revenue,
    ROUND(revenue / active_customers, 2) AS revenue_per_customer,
    ROUND(AVG(revenue / active_customers) OVER (
        ORDER BY month ROWS BETWEEN 11 PRECEDING AND CURRENT ROW
    ), 2) AS rolling_12m_rev_per_customer
FROM monthly
ORDER BY month;


-- ─────────────────────────────────────────────────────────────
-- 42. BRAND PERFORMANCE ANALYSIS
-- Compare brand-level metrics
-- ─────────────────────────────────────────────────────────────
SELECT
    p.brand,
    c.category_name,
    COUNT(DISTINCT oi.order_item_id) AS items_sold,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.profit), 2) AS profit,
    ROUND(SUM(oi.profit) / NULLIF(SUM(oi.line_total), 0) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(oi.unit_price), 2) AS avg_price
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN categories c ON c.category_id = p.category_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY p.brand, c.category_name
ORDER BY revenue DESC
LIMIT 20;


-- ─────────────────────────────────────────────────────────────
-- 43. PROFITABILITY MATRIX - Category x Region
-- Which category-region combos are most profitable?
-- ─────────────────────────────────────────────────────────────
SELECT
    c.category_name,
    r.region_name,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.profit), 2) AS profit,
    ROUND(SUM(oi.profit) / NULLIF(SUM(oi.line_total), 0) * 100, 2) AS margin_pct
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN categories c ON c.category_id = p.category_id
JOIN orders o ON o.order_id = oi.order_id
JOIN customers cu ON cu.customer_id = o.customer_id
JOIN regions r ON r.region_id = cu.region_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY c.category_name, r.region_name
ORDER BY c.category_name, profit DESC;


-- ─────────────────────────────────────────────────────────────
-- 44. SALES FORECASTING PREP - Monthly Aggregates
-- Base data for time series forecasting
-- ─────────────────────────────────────────────────────────────
SELECT
    DATE_TRUNC('month', o.order_date)::DATE AS month,
    EXTRACT(YEAR FROM o.order_date)::INT AS year,
    EXTRACT(MONTH FROM o.order_date)::INT AS month_num,
    EXTRACT(DOW FROM DATE_TRUNC('month', o.order_date)) AS start_day_of_week,
    COUNT(DISTINCT o.order_id) AS orders,
    COUNT(DISTINCT o.customer_id) AS active_customers,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.profit), 2) AS profit,
    ROUND(AVG(oi.discount_pct), 2) AS avg_discount_pct,
    ROUND(SUM(o.shipping_cost), 2) AS total_shipping
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled')
GROUP BY DATE_TRUNC('month', o.order_date),
         EXTRACT(YEAR FROM o.order_date),
         EXTRACT(MONTH FROM o.order_date)
ORDER BY month;


-- ─────────────────────────────────────────────────────────────
-- 45. HIGH-VALUE ORDERS (Top 1%)
-- Identify exceptionally large orders
-- ─────────────────────────────────────────────────────────────
WITH order_totals AS (
    SELECT
        o.order_id,
        o.customer_id,
        o.order_date,
        o.sales_channel,
        SUM(oi.line_total) AS revenue,
        PERCENT_RANK() OVER (ORDER BY SUM(oi.line_total)) AS pct_rank
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY o.order_id, o.customer_id, o.order_date, o.sales_channel
)
SELECT
    order_id,
    customer_id,
    order_date,
    sales_channel,
    ROUND(revenue, 2) AS revenue,
    ROUND(pct_rank * 100, 2) AS percentile
FROM order_totals
WHERE pct_rank >= 0.99
ORDER BY revenue DESC;


-- ─────────────────────────────────────────────────────────────
-- 46. CUSTOMER CHURN RISK
-- Identify customers who haven't ordered recently
-- ─────────────────────────────────────────────────────────────
WITH customer_recency AS (
    SELECT
        o.customer_id,
        cu.segment,
        r.region_name,
        MAX(o.order_date) AS last_order,
        COUNT(DISTINCT o.order_id) AS lifetime_orders,
        SUM(oi.line_total) AS lifetime_spend,
        DATE '2024-12-31' - MAX(o.order_date) AS days_since_last_order
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN customers cu ON cu.customer_id = o.customer_id
    JOIN regions r ON r.region_id = cu.region_id
    WHERE o.status NOT IN ('Cancelled')
    GROUP BY o.customer_id, cu.segment, r.region_name
)
SELECT
    CASE
        WHEN days_since_last_order <= 90  THEN 'Active (0-90 days)'
        WHEN days_since_last_order <= 180 THEN 'Warm (91-180 days)'
        WHEN days_since_last_order <= 365 THEN 'Cooling (181-365 days)'
        ELSE 'Churned (365+ days)'
    END AS churn_status,
    COUNT(*) AS customers,
    ROUND(AVG(lifetime_orders), 1) AS avg_orders,
    ROUND(AVG(lifetime_spend), 2) AS avg_spend,
    ROUND(SUM(lifetime_spend), 2) AS total_at_risk_revenue
FROM customer_recency
GROUP BY
    CASE
        WHEN days_since_last_order <= 90  THEN 'Active (0-90 days)'
        WHEN days_since_last_order <= 180 THEN 'Warm (91-180 days)'
        WHEN days_since_last_order <= 365 THEN 'Cooling (181-365 days)'
        ELSE 'Churned (365+ days)'
    END
ORDER BY MIN(days_since_last_order);
