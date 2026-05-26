# Data Dictionary

## Overview

This document describes the schema and fields for the NovaMart sales analytics database. The dataset covers 3 years of retail sales operations (Jan 2022 - Dec 2024) across the United States.

---

## Table: `customers`

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| customer_id | VARCHAR(15) | Unique customer identifier | PK, format: `CUST-00001` |
| first_name | VARCHAR(50) | Customer first name | |
| last_name | VARCHAR(50) | Customer last name | |
| email | VARCHAR(150) | Email address | Nullable; placeholder used for ~2% |
| gender | CHAR(1) | M or F | |
| age | INTEGER | Customer age at registration | Range: 18-90, imputed where missing |
| segment | VARCHAR(30) | Business segment | Consumer, Corporate, Small Business, Home Office |
| region_id | INTEGER | FK to regions table | |
| registration_date | DATE | Date customer was created | |

## Table: `products`

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| product_id | VARCHAR(15) | Unique product identifier | PK, format: `PRD-1001` |
| product_name | VARCHAR(200) | Full product name | Includes brand + descriptor |
| category_id | INTEGER | FK to categories table | |
| unit_price | NUMERIC(10,2) | Standard retail price | |
| unit_cost | NUMERIC(10,2) | Cost of goods | Always < unit_price |
| weight_kg | NUMERIC(6,2) | Product weight in kg | Used for shipping calculations |
| brand | VARCHAR(100) | Brand name | |

## Table: `categories`

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| category_id | SERIAL | Auto-increment PK | |
| category_name | VARCHAR(100) | Top-level category | Electronics, Furniture, Office Supplies, Clothing, Home & Kitchen |
| sub_category | VARCHAR(100) | Sub-category name | e.g., Laptops, Chairs, Paper |

## Table: `orders`

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| order_id | VARCHAR(15) | Unique order identifier | PK, format: `ORD-000001` |
| customer_id | VARCHAR(15) | FK to customers | |
| order_date | DATE | Date order was placed | Range: 2022-01-01 to 2024-12-31 |
| status | VARCHAR(20) | Order fulfillment status | Delivered, Shipped, Processing, Pending, Returned, Cancelled |
| sales_channel | VARCHAR(30) | How the order was placed | Online, In-Store, Phone, Marketplace |
| payment_method | VARCHAR(30) | Payment type | Credit Card, Debit Card, PayPal, Bank Transfer, Cash, Gift Card |
| shipping_method | VARCHAR(30) | Delivery method | Standard, Express, Next-Day, Free Shipping, Store Pickup |
| shipping_cost | NUMERIC(8,2) | Shipping charge | $0 for Free Shipping and Store Pickup |
| order_total | NUMERIC(12,2) | Total order value (sum of line totals) | |

## Table: `order_items`

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| order_item_id | INTEGER | Unique line item ID | PK |
| order_id | VARCHAR(15) | FK to orders | |
| product_id | VARCHAR(15) | FK to products | |
| quantity | INTEGER | Units purchased | Range: 1-5 |
| unit_price | NUMERIC(10,2) | Actual selling price | May differ ±5% from catalog price |
| discount_pct | NUMERIC(5,2) | Discount percentage applied | 0-30% |
| discount_amount | NUMERIC(10,2) | Dollar discount amount | |
| line_total | NUMERIC(12,2) | Net revenue for this line | `unit_price * qty - discount_amount` |
| cost | NUMERIC(10,2) | COGS for this line | `unit_cost * qty` |
| profit | NUMERIC(10,2) | Line profit | `line_total - cost` |

## Table: `regions`

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| region_id | SERIAL | Auto-increment PK | |
| region_name | VARCHAR(50) | Business region | West, East, South, Central |
| state | VARCHAR(50) | US State name | |
| city | VARCHAR(100) | City name | |

## Table: `sales_targets`

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| target_id | SERIAL | Auto-increment PK | |
| year | INTEGER | Target year | 2022-2024 |
| month | INTEGER | Target month | 1-12 |
| region_name | VARCHAR(50) | Region | |
| sales_target | NUMERIC(12,2) | Monthly revenue target | |

---

## Relationships

```
regions (1) ──── (N) customers
categories (1) ──── (N) products
customers (1) ──── (N) orders
orders (1) ──── (N) order_items
products (1) ──── (N) order_items
```

## Data Quality Notes

- ~2% of customer emails were missing in raw data (filled with placeholder)
- ~3% of customer ages were missing (imputed with segment median)
- ~1.5% of shipping costs were null (imputed with shipping method median)
- ~0.8% of payment methods were missing (marked as "Unknown")
- 150 duplicate order items were removed during cleaning
- 30 duplicate customer records were removed during cleaning
