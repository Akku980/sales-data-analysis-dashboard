"""
Data Cleaning Script
--------------------
Cleans the raw NovaMart sales dataset:
  - Handles missing values
  - Removes duplicates
  - Validates data types and ranges
  - Outputs cleaned CSV files

Run from project root:
    python scripts/data_cleaning.py
"""

import pandas as pd
import numpy as np
import os

RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
CLEAN_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'cleaned')
os.makedirs(CLEAN_DIR, exist_ok=True)

def clean_customers():
    print('\n--- Cleaning Customers ---')
    df = pd.read_csv(os.path.join(RAW_DIR, 'customers.csv'))
    print(f'Raw rows: {len(df)}')
    
    # Check duplicates
    dups = df.duplicated(subset=['customer_id'], keep='first').sum()
    print(f'Duplicate customer_ids found: {dups}')
    df = df.drop_duplicates(subset=['customer_id'], keep='first')
    print(f'After dedup: {len(df)}')
    
    # Missing values summary
    print(f'Missing emails: {df["email"].isna().sum()}')
    print(f'Missing ages: {df["age"].isna().sum()}')
    
    # Fill missing emails with placeholder
    df['email'] = df['email'].fillna('unknown@novamart.com')
    
    # Fill missing age with median age per segment
    median_ages = df.groupby('segment')['age'].transform('median')
    df['age'] = df['age'].fillna(median_ages).astype(int)
    
    # Validate age range
    df.loc[df['age'] < 18, 'age'] = 18
    df.loc[df['age'] > 90, 'age'] = 90
    
    # Standardize gender
    df['gender'] = df['gender'].str.upper().str.strip()
    
    # Parse dates
    df['registration_date'] = pd.to_datetime(df['registration_date'])
    
    print(f'Cleaned rows: {len(df)}')
    df.to_csv(os.path.join(CLEAN_DIR, 'customers_cleaned.csv'), index=False)
    return df


def clean_products():
    print('\n--- Cleaning Products ---')
    df = pd.read_csv(os.path.join(RAW_DIR, 'products.csv'))
    print(f'Raw rows: {len(df)}')
    
    dups = df.duplicated(subset=['product_id'], keep='first').sum()
    print(f'Duplicate product_ids: {dups}')
    df = df.drop_duplicates(subset=['product_id'], keep='first')
    
    # Validate prices
    invalid_prices = (df['unit_price'] <= 0).sum()
    print(f'Invalid prices (<=0): {invalid_prices}')
    
    # Ensure cost < price
    mismatch = (df['unit_cost'] >= df['unit_price']).sum()
    print(f'Cost >= Price rows: {mismatch}')
    df.loc[df['unit_cost'] >= df['unit_price'], 'unit_cost'] = df['unit_price'] * 0.7
    
    print(f'Cleaned rows: {len(df)}')
    df.to_csv(os.path.join(CLEAN_DIR, 'products_cleaned.csv'), index=False)
    return df


def clean_orders(valid_customer_ids):
    print('\n--- Cleaning Orders ---')
    df = pd.read_csv(os.path.join(RAW_DIR, 'orders.csv'))
    print(f'Raw rows: {len(df)}')
    
    dups = df.duplicated(subset=['order_id'], keep='first').sum()
    print(f'Duplicate order_ids: {dups}')
    df = df.drop_duplicates(subset=['order_id'], keep='first')
    
    # Validate foreign keys
    orphaned = ~df['customer_id'].isin(valid_customer_ids)
    print(f'Orphaned orders (invalid customer_id): {orphaned.sum()}')
    df = df[~orphaned]
    
    # Missing values
    print(f'Missing shipping_cost: {df["shipping_cost"].isna().sum()}')
    print(f'Missing payment_method: {df["payment_method"].isna().sum()}')
    
    # Fill missing shipping cost with median by shipping method
    medians = df.groupby('shipping_method')['shipping_cost'].transform('median')
    df['shipping_cost'] = df['shipping_cost'].fillna(medians)
    
    # Fill missing payment method
    df['payment_method'] = df['payment_method'].fillna('Unknown')
    
    # Parse dates
    df['order_date'] = pd.to_datetime(df['order_date'])
    
    # Validate order totals
    neg_totals = (df['order_total'] < 0).sum()
    print(f'Negative order totals: {neg_totals}')
    
    print(f'Cleaned rows: {len(df)}')
    df.to_csv(os.path.join(CLEAN_DIR, 'orders_cleaned.csv'), index=False)
    return df


def clean_order_items(valid_order_ids, valid_product_ids):
    print('\n--- Cleaning Order Items ---')
    df = pd.read_csv(os.path.join(RAW_DIR, 'order_items.csv'))
    print(f'Raw rows: {len(df)}')
    
    # Duplicates by order_item_id
    dups = df.duplicated(subset=['order_item_id'], keep='first').sum()
    print(f'Duplicate order_item_ids: {dups}')
    df = df.drop_duplicates(subset=['order_item_id'], keep='first')
    
    # Validate foreign keys
    orphaned_orders = ~df['order_id'].isin(valid_order_ids)
    orphaned_products = ~df['product_id'].isin(valid_product_ids)
    print(f'Orphaned items (invalid order_id): {orphaned_orders.sum()}')
    print(f'Orphaned items (invalid product_id): {orphaned_products.sum()}')
    df = df[~orphaned_orders & ~orphaned_products]
    
    # Validate quantities
    bad_qty = (df['quantity'] <= 0).sum()
    print(f'Invalid quantities (<=0): {bad_qty}')
    df = df[df['quantity'] > 0]
    
    # Recalculate profit to ensure consistency
    df['profit'] = (df['line_total'] - df['cost']).round(2)
    
    print(f'Cleaned rows: {len(df)}')
    df.to_csv(os.path.join(CLEAN_DIR, 'order_items_cleaned.csv'), index=False)
    return df


if __name__ == '__main__':
    print('=' * 50)
    print('NovaMart Data Cleaning Pipeline')
    print('=' * 50)
    
    customers = clean_customers()
    products = clean_products()
    orders = clean_orders(set(customers['customer_id']))
    items = clean_order_items(set(orders['order_id']), set(products['product_id']))
    
    print('\n' + '=' * 50)
    print('Cleaning Summary:')
    print(f'  Customers: {len(customers):,}')
    print(f'  Products:  {len(products):,}')
    print(f'  Orders:    {len(orders):,}')
    print(f'  Items:     {len(items):,}')
    print('=' * 50)
    
    # Data quality report
    print('\nData Quality Report:')
    print(f'  Customer null emails fixed: filled with placeholder')
    print(f'  Customer null ages fixed: filled with segment median')
    print(f'  Order missing shipping costs: filled with method median')
    print(f'  Order missing payment methods: marked as Unknown')
    print(f'  Duplicate records removed across all tables')
    print(f'  Foreign key integrity validated')
