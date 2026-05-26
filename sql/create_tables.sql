-- ============================================================
-- Create & Load Tables from CSV
-- ============================================================
-- Run this after schema.sql to populate the database.
-- Assumes CSV files are in a known path; adjust COPY paths as needed.
--
-- For local PostgreSQL:
--   psql -d novamart -f sql/schema.sql
--   psql -d novamart -f sql/create_tables.sql
--
-- For SQLite users: see the sqlite_load.py script in scripts/
-- ============================================================

-- Step 1: Create the database (run separately if needed)
-- CREATE DATABASE novamart;

-- Step 2: Populate regions from distinct values in customers data
-- (this runs after the raw customer CSV is loaded into a staging table)

-- Create staging tables for CSV import
DROP TABLE IF EXISTS stg_customers;
CREATE TEMP TABLE stg_customers (
    customer_id       VARCHAR(15),
    first_name        VARCHAR(50),
    last_name         VARCHAR(50),
    email             VARCHAR(150),
    gender            CHAR(1),
    age               INTEGER,
    segment           VARCHAR(30),
    region            VARCHAR(50),
    state             VARCHAR(50),
    city              VARCHAR(100),
    registration_date DATE
);

-- Load raw customers CSV
-- Adjust path to your local setup
\COPY stg_customers FROM 'data/cleaned/customers_cleaned.csv' WITH CSV HEADER;

-- Populate regions from customer data
INSERT INTO regions (region_name, state, city)
SELECT DISTINCT region, state, city
FROM stg_customers
ON CONFLICT DO NOTHING;

-- Populate customers with region_id lookup
INSERT INTO customers (customer_id, first_name, last_name, email, gender, age,
                       segment, region_id, registration_date)
SELECT
    sc.customer_id,
    sc.first_name,
    sc.last_name,
    sc.email,
    sc.gender,
    sc.age,
    sc.segment,
    r.region_id,
    sc.registration_date
FROM stg_customers sc
JOIN regions r ON r.region_name = sc.region
              AND r.state = sc.state
              AND r.city = sc.city
ON CONFLICT (customer_id) DO NOTHING;

DROP TABLE stg_customers;

-- Load categories from products
DROP TABLE IF EXISTS stg_products;
CREATE TEMP TABLE stg_products (
    product_id    VARCHAR(15),
    product_name  VARCHAR(200),
    category      VARCHAR(100),
    sub_category  VARCHAR(100),
    unit_price    NUMERIC(10,2),
    unit_cost     NUMERIC(10,2),
    weight_kg     NUMERIC(6,2),
    brand         VARCHAR(100)
);

\COPY stg_products FROM 'data/cleaned/products_cleaned.csv' WITH CSV HEADER;

INSERT INTO categories (category_name, sub_category)
SELECT DISTINCT category, sub_category
FROM stg_products
ON CONFLICT DO NOTHING;

INSERT INTO products (product_id, product_name, category_id, unit_price,
                      unit_cost, weight_kg, brand)
SELECT
    sp.product_id,
    sp.product_name,
    c.category_id,
    sp.unit_price,
    sp.unit_cost,
    sp.weight_kg,
    sp.brand
FROM stg_products sp
JOIN categories c ON c.category_name = sp.category
                  AND c.sub_category = sp.sub_category
ON CONFLICT (product_id) DO NOTHING;

DROP TABLE stg_products;

-- Load orders
\COPY orders FROM 'data/cleaned/orders_cleaned.csv' WITH CSV HEADER;

-- Load order items
\COPY order_items FROM 'data/cleaned/order_items_cleaned.csv' WITH CSV HEADER;

-- Load sales targets
DROP TABLE IF EXISTS stg_targets;
CREATE TEMP TABLE stg_targets (
    year         INTEGER,
    month        INTEGER,
    region_name  VARCHAR(50),
    sales_target NUMERIC(12,2)
);

\COPY stg_targets FROM 'data/raw/sales_targets.csv' WITH CSV HEADER;

INSERT INTO sales_targets (year, month, region_name, sales_target)
SELECT year, month, region_name, sales_target
FROM stg_targets
ON CONFLICT DO NOTHING;

DROP TABLE stg_targets;

-- Verify row counts
SELECT 'regions' AS table_name, COUNT(*) AS row_count FROM regions
UNION ALL
SELECT 'categories', COUNT(*) FROM categories
UNION ALL
SELECT 'customers', COUNT(*) FROM customers
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'sales_targets', COUNT(*) FROM sales_targets
ORDER BY table_name;
