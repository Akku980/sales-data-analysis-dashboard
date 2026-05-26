"""Generate the data cleaning Jupyter notebook programmatically."""
import nbformat as nbf
import os

nb = nbf.v4.new_notebook()
nb['metadata'] = {
    'kernelspec': {
        'display_name': 'Python 3',
        'language': 'python',
        'name': 'python3'
    }
}

cells = []

# Title
cells.append(nbf.v4.new_markdown_cell(
    "# NovaMart Sales Data - Cleaning & Exploration\n\n"
    "This notebook walks through the data cleaning process for the NovaMart sales dataset.\n"
    "We handle missing values, remove duplicates, validate data integrity, and perform\n"
    "initial exploratory analysis before loading into the database.\n\n"
    "**Dataset:** ~46K orders, ~104K order items, 8K customers, 296 products (2022-2024)"
))

# Imports
cells.append(nbf.v4.new_code_cell(
    "import pandas as pd\n"
    "import numpy as np\n"
    "import matplotlib.pyplot as plt\n"
    "import seaborn as sns\n"
    "import warnings\n"
    "warnings.filterwarnings('ignore')\n\n"
    "plt.style.use('seaborn-v0_8-whitegrid')\n"
    "pd.set_option('display.max_columns', None)\n"
    "pd.set_option('display.float_format', '{:.2f}'.format)"
))

# Load raw data
cells.append(nbf.v4.new_markdown_cell("## 1. Load Raw Data"))
cells.append(nbf.v4.new_code_cell(
    "customers_raw = pd.read_csv('../data/raw/customers.csv')\n"
    "products_raw = pd.read_csv('../data/raw/products.csv')\n"
    "orders_raw = pd.read_csv('../data/raw/orders.csv')\n"
    "items_raw = pd.read_csv('../data/raw/order_items.csv')\n"
    "targets = pd.read_csv('../data/raw/sales_targets.csv')\n\n"
    "print('Dataset shapes:')\n"
    "for name, df in [('Customers', customers_raw), ('Products', products_raw),\n"
    "                  ('Orders', orders_raw), ('Order Items', items_raw), ('Targets', targets)]:\n"
    "    print(f'  {name}: {df.shape[0]:,} rows x {df.shape[1]} columns')"
))

# Initial exploration
cells.append(nbf.v4.new_markdown_cell("## 2. Initial Data Exploration"))
cells.append(nbf.v4.new_code_cell(
    "customers_raw.head()"
))
cells.append(nbf.v4.new_code_cell(
    "customers_raw.info()"
))
cells.append(nbf.v4.new_code_cell(
    "orders_raw.describe()"
))

# Missing values
cells.append(nbf.v4.new_markdown_cell(
    "## 3. Missing Values Analysis\n\n"
    "Let's check for missing values across all tables."
))
cells.append(nbf.v4.new_code_cell(
    "def missing_summary(df, name):\n"
    "    missing = df.isnull().sum()\n"
    "    missing = missing[missing > 0]\n"
    "    if len(missing) == 0:\n"
    "        print(f'{name}: No missing values')\n"
    "    else:\n"
    "        pct = (missing / len(df) * 100).round(2)\n"
    "        print(f'\\n{name}:')\n"
    "        for col in missing.index:\n"
    "            print(f'  {col}: {missing[col]:,} missing ({pct[col]}%)')\n\n"
    "for name, df in [('Customers', customers_raw), ('Products', products_raw),\n"
    "                  ('Orders', orders_raw), ('Order Items', items_raw)]:\n"
    "    missing_summary(df, name)"
))

# Duplicates
cells.append(nbf.v4.new_markdown_cell("## 4. Duplicate Detection"))
cells.append(nbf.v4.new_code_cell(
    "print('Duplicate records:')\n"
    "print(f'  Customers (by customer_id): {customers_raw.duplicated(subset=[\"customer_id\"]).sum()}')\n"
    "print(f'  Products (by product_id):   {products_raw.duplicated(subset=[\"product_id\"]).sum()}')\n"
    "print(f'  Orders (by order_id):       {orders_raw.duplicated(subset=[\"order_id\"]).sum()}')\n"
    "print(f'  Items (by order_item_id):   {items_raw.duplicated(subset=[\"order_item_id\"]).sum()}')"
))

# Clean customers
cells.append(nbf.v4.new_markdown_cell(
    "## 5. Data Cleaning\n\n"
    "### 5.1 Customers"
))
cells.append(nbf.v4.new_code_cell(
    "customers = customers_raw.drop_duplicates(subset=['customer_id'], keep='first').copy()\n\n"
    "# Fill missing emails\n"
    "customers['email'] = customers['email'].fillna('unknown@novamart.com')\n\n"
    "# Fill missing age with segment median\n"
    "customers['age'] = customers.groupby('segment')['age'].transform(\n"
    "    lambda x: x.fillna(x.median())\n"
    ").astype(int)\n\n"
    "# Clip age to valid range\n"
    "customers['age'] = customers['age'].clip(18, 90)\n\n"
    "# Parse dates\n"
    "customers['registration_date'] = pd.to_datetime(customers['registration_date'])\n\n"
    "print(f'Customers after cleaning: {len(customers):,}')\n"
    "print(f'Remaining nulls: {customers.isnull().sum().sum()}')"
))

# Clean orders
cells.append(nbf.v4.new_markdown_cell("### 5.2 Orders"))
cells.append(nbf.v4.new_code_cell(
    "orders = orders_raw.drop_duplicates(subset=['order_id'], keep='first').copy()\n\n"
    "# Fill missing shipping cost with median per shipping method\n"
    "orders['shipping_cost'] = orders.groupby('shipping_method')['shipping_cost'].transform(\n"
    "    lambda x: x.fillna(x.median())\n"
    ")\n\n"
    "# Fill missing payment method\n"
    "orders['payment_method'] = orders['payment_method'].fillna('Unknown')\n\n"
    "orders['order_date'] = pd.to_datetime(orders['order_date'])\n\n"
    "print(f'Orders after cleaning: {len(orders):,}')\n"
    "print(f'Remaining nulls: {orders.isnull().sum().sum()}')"
))

# Clean items
cells.append(nbf.v4.new_markdown_cell("### 5.3 Order Items"))
cells.append(nbf.v4.new_code_cell(
    "items = items_raw.drop_duplicates(subset=['order_item_id'], keep='first').copy()\n\n"
    "# Validate foreign keys\n"
    "valid_orders = set(orders['order_id'])\n"
    "valid_products = set(products_raw['product_id'])\n"
    "items = items[items['order_id'].isin(valid_orders) & items['product_id'].isin(valid_products)]\n\n"
    "# Recalculate profit\n"
    "items['profit'] = (items['line_total'] - items['cost']).round(2)\n\n"
    "print(f'Order items after cleaning: {len(items):,}')"
))

# Exploratory charts
cells.append(nbf.v4.new_markdown_cell(
    "## 6. Exploratory Data Analysis\n\n"
    "Quick visuals before moving to SQL and Power BI."
))

cells.append(nbf.v4.new_code_cell(
    "# Orders over time\n"
    "monthly_orders = orders.set_index('order_date').resample('M')['order_id'].count()\n\n"
    "fig, ax = plt.subplots(figsize=(12, 4))\n"
    "monthly_orders.plot(ax=ax, color='#2196F3', linewidth=2)\n"
    "ax.set_title('Monthly Order Volume (2022-2024)', fontsize=14)\n"
    "ax.set_xlabel('')\n"
    "ax.set_ylabel('Orders')\n"
    "plt.tight_layout()\n"
    "plt.show()"
))

cells.append(nbf.v4.new_code_cell(
    "# Revenue by category\n"
    "merged = items.merge(products_raw[['product_id','category']], on='product_id')\n"
    "cat_rev = merged.groupby('category')['line_total'].sum().sort_values(ascending=True)\n\n"
    "fig, ax = plt.subplots(figsize=(8, 4))\n"
    "cat_rev.plot(kind='barh', ax=ax, color='#4CAF50')\n"
    "ax.set_title('Revenue by Category', fontsize=14)\n"
    "ax.set_xlabel('Revenue ($)')\n"
    "ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))\n"
    "plt.tight_layout()\n"
    "plt.show()"
))

cells.append(nbf.v4.new_code_cell(
    "# Customer segment distribution\n"
    "fig, axes = plt.subplots(1, 2, figsize=(12, 4))\n\n"
    "customers['segment'].value_counts().plot(kind='pie', ax=axes[0], autopct='%1.1f%%',\n"
    "    colors=['#2196F3','#FF9800','#4CAF50','#E91E63'])\n"
    "axes[0].set_title('Customer Segments')\n"
    "axes[0].set_ylabel('')\n\n"
    "customers['region'].value_counts().plot(kind='bar', ax=axes[1], color='#607D8B')\n"
    "axes[1].set_title('Customers by Region')\n"
    "axes[1].set_ylabel('Count')\n\n"
    "plt.tight_layout()\n"
    "plt.show()"
))

# Save cleaned data
cells.append(nbf.v4.new_markdown_cell("## 7. Export Cleaned Data"))
cells.append(nbf.v4.new_code_cell(
    "# Save cleaned datasets\n"
    "customers.to_csv('../data/cleaned/customers_cleaned.csv', index=False)\n"
    "products_raw.to_csv('../data/cleaned/products_cleaned.csv', index=False)\n"
    "orders.to_csv('../data/cleaned/orders_cleaned.csv', index=False)\n"
    "items.to_csv('../data/cleaned/order_items_cleaned.csv', index=False)\n\n"
    "print('Cleaned datasets saved to data/cleaned/')\n"
    "print(f'  customers_cleaned.csv  - {len(customers):,} rows')\n"
    "print(f'  products_cleaned.csv   - {len(products_raw):,} rows')\n"
    "print(f'  orders_cleaned.csv     - {len(orders):,} rows')\n"
    "print(f'  order_items_cleaned.csv - {len(items):,} rows')"
))

cells.append(nbf.v4.new_markdown_cell(
    "## Summary\n\n"
    "| Issue | Count | Resolution |\n"
    "|-------|-------|------------|\n"
    "| Duplicate customers | 30 | Removed (kept first) |\n"
    "| Duplicate order items | 150 | Removed (kept first) |\n"
    "| Missing customer emails | ~152 | Filled with placeholder |\n"
    "| Missing customer ages | ~225 | Filled with segment median |\n"
    "| Missing shipping costs | ~699 | Filled with method median |\n"
    "| Missing payment methods | ~354 | Marked as 'Unknown' |\n\n"
    "Data is now clean and ready for SQL analysis and Power BI visualization."
))

nb['cells'] = cells

out_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'notebooks', 'data_cleaning.ipynb')
with open(out_path, 'w') as f:
    nbf.write(nb, f)

print(f'Notebook created: {out_path}')
