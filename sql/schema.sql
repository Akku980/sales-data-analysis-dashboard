-- ============================================================
-- NovaMart Sales Database Schema
-- Database: PostgreSQL 14+
-- Author: Aakash
-- Description: Normalized schema for retail sales analytics
-- ============================================================

-- Drop tables if they exist (in dependency order)
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS sales_targets CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS regions CASCADE;

-- ============================================================
-- REGIONS
-- ============================================================
CREATE TABLE regions (
    region_id   SERIAL PRIMARY KEY,
    region_name VARCHAR(50) NOT NULL UNIQUE,
    state       VARCHAR(50) NOT NULL,
    city        VARCHAR(100) NOT NULL,
    UNIQUE(region_name, state, city)
);

-- ============================================================
-- CATEGORIES
-- ============================================================
CREATE TABLE categories (
    category_id     SERIAL PRIMARY KEY,
    category_name   VARCHAR(100) NOT NULL,
    sub_category    VARCHAR(100) NOT NULL,
    UNIQUE(category_name, sub_category)
);

-- ============================================================
-- CUSTOMERS
-- ============================================================
CREATE TABLE customers (
    customer_id       VARCHAR(15) PRIMARY KEY,
    first_name        VARCHAR(50) NOT NULL,
    last_name         VARCHAR(50) NOT NULL,
    email             VARCHAR(150),
    gender            CHAR(1) CHECK (gender IN ('M', 'F')),
    age               INTEGER CHECK (age BETWEEN 0 AND 120),
    segment           VARCHAR(30) NOT NULL,
    region_id         INTEGER REFERENCES regions(region_id),
    registration_date DATE NOT NULL
);

CREATE INDEX idx_customers_segment ON customers(segment);
CREATE INDEX idx_customers_region ON customers(region_id);

-- ============================================================
-- PRODUCTS
-- ============================================================
CREATE TABLE products (
    product_id    VARCHAR(15) PRIMARY KEY,
    product_name  VARCHAR(200) NOT NULL,
    category_id   INTEGER REFERENCES categories(category_id),
    unit_price    NUMERIC(10,2) NOT NULL CHECK (unit_price >= 0),
    unit_cost     NUMERIC(10,2) NOT NULL CHECK (unit_cost >= 0),
    weight_kg     NUMERIC(6,2),
    brand         VARCHAR(100)
);

CREATE INDEX idx_products_category ON products(category_id);

-- ============================================================
-- ORDERS
-- ============================================================
CREATE TABLE orders (
    order_id        VARCHAR(15) PRIMARY KEY,
    customer_id     VARCHAR(15) NOT NULL REFERENCES customers(customer_id),
    order_date      DATE NOT NULL,
    status          VARCHAR(20) NOT NULL CHECK (status IN ('Delivered','Shipped','Processing','Pending','Returned','Cancelled')),
    sales_channel   VARCHAR(30) NOT NULL,
    payment_method  VARCHAR(30),
    shipping_method VARCHAR(30) NOT NULL,
    shipping_cost   NUMERIC(8,2),
    order_total     NUMERIC(12,2) NOT NULL
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_status ON orders(status);

-- ============================================================
-- ORDER ITEMS
-- ============================================================
CREATE TABLE order_items (
    order_item_id   INTEGER PRIMARY KEY,
    order_id        VARCHAR(15) NOT NULL REFERENCES orders(order_id),
    product_id      VARCHAR(15) NOT NULL REFERENCES products(product_id),
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_price      NUMERIC(10,2) NOT NULL,
    discount_pct    NUMERIC(5,2) DEFAULT 0,
    discount_amount NUMERIC(10,2) DEFAULT 0,
    line_total      NUMERIC(12,2) NOT NULL,
    cost            NUMERIC(10,2) NOT NULL,
    profit          NUMERIC(10,2) NOT NULL
);

CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);

-- ============================================================
-- SALES TARGETS
-- ============================================================
CREATE TABLE sales_targets (
    target_id    SERIAL PRIMARY KEY,
    year         INTEGER NOT NULL CHECK (year BETWEEN 2020 AND 2030),
    month        INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    region_name  VARCHAR(50) NOT NULL,
    sales_target NUMERIC(12,2) NOT NULL,
    UNIQUE(year, month, region_name)
);
