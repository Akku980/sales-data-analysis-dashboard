"""
Sales Dataset Generator
-----------------------
Generates a realistic synthetic sales dataset with 100K+ order items
spanning 3 years of business operations for a mid-size retail company.

The dataset simulates "NovaMart" - a fictional multi-channel retailer
operating across the United States.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Region & Geography ──────────────────────────────────────────────
REGIONS = {
    'West': {
        'states': ['California', 'Washington', 'Oregon', 'Nevada', 'Arizona', 'Colorado', 'Utah'],
        'cities': {
            'California': ['Los Angeles', 'San Francisco', 'San Diego', 'Sacramento', 'San Jose'],
            'Washington': ['Seattle', 'Tacoma', 'Spokane'],
            'Oregon': ['Portland', 'Eugene', 'Salem'],
            'Nevada': ['Las Vegas', 'Reno'],
            'Arizona': ['Phoenix', 'Tucson', 'Scottsdale'],
            'Colorado': ['Denver', 'Colorado Springs', 'Boulder'],
            'Utah': ['Salt Lake City', 'Provo'],
        }
    },
    'East': {
        'states': ['New York', 'Pennsylvania', 'Massachusetts', 'New Jersey', 'Connecticut', 'Virginia', 'Maryland'],
        'cities': {
            'New York': ['New York City', 'Buffalo', 'Albany', 'Rochester'],
            'Pennsylvania': ['Philadelphia', 'Pittsburgh', 'Harrisburg'],
            'Massachusetts': ['Boston', 'Cambridge', 'Worcester'],
            'New Jersey': ['Newark', 'Jersey City', 'Trenton'],
            'Connecticut': ['Hartford', 'New Haven', 'Stamford'],
            'Virginia': ['Richmond', 'Virginia Beach', 'Arlington'],
            'Maryland': ['Baltimore', 'Annapolis', 'Rockville'],
        }
    },
    'South': {
        'states': ['Texas', 'Florida', 'Georgia', 'North Carolina', 'Tennessee', 'Louisiana'],
        'cities': {
            'Texas': ['Houston', 'Dallas', 'Austin', 'San Antonio', 'Fort Worth'],
            'Florida': ['Miami', 'Orlando', 'Tampa', 'Jacksonville'],
            'Georgia': ['Atlanta', 'Savannah', 'Augusta'],
            'North Carolina': ['Charlotte', 'Raleigh', 'Durham'],
            'Tennessee': ['Nashville', 'Memphis', 'Knoxville'],
            'Louisiana': ['New Orleans', 'Baton Rouge'],
        }
    },
    'Central': {
        'states': ['Illinois', 'Ohio', 'Michigan', 'Minnesota', 'Wisconsin', 'Indiana', 'Missouri'],
        'cities': {
            'Illinois': ['Chicago', 'Springfield', 'Naperville'],
            'Ohio': ['Columbus', 'Cleveland', 'Cincinnati'],
            'Michigan': ['Detroit', 'Grand Rapids', 'Ann Arbor'],
            'Minnesota': ['Minneapolis', 'Saint Paul', 'Rochester'],
            'Wisconsin': ['Milwaukee', 'Madison', 'Green Bay'],
            'Indiana': ['Indianapolis', 'Fort Wayne', 'Bloomington'],
            'Missouri': ['Kansas City', 'St. Louis', 'Springfield'],
        }
    }
}

# region weights (West slightly higher - tech hub spending)
REGION_WEIGHTS = {'West': 0.30, 'East': 0.28, 'South': 0.25, 'Central': 0.17}

# ── Product Catalog ──────────────────────────────────────────────────
CATEGORIES = {
    'Electronics': {
        'sub_categories': {
            'Laptops': {'price_range': (450, 2200), 'margin': (0.08, 0.18), 'weight_kg': (1.2, 3.5)},
            'Smartphones': {'price_range': (199, 1399), 'margin': (0.10, 0.22), 'weight_kg': (0.15, 0.25)},
            'Tablets': {'price_range': (149, 999), 'margin': (0.12, 0.20), 'weight_kg': (0.3, 0.8)},
            'Headphones': {'price_range': (29, 449), 'margin': (0.25, 0.55), 'weight_kg': (0.1, 0.4)},
            'Monitors': {'price_range': (129, 899), 'margin': (0.10, 0.20), 'weight_kg': (3.0, 8.0)},
            'Accessories': {'price_range': (9, 79), 'margin': (0.40, 0.65), 'weight_kg': (0.05, 0.5)},
        }
    },
    'Furniture': {
        'sub_categories': {
            'Desks': {'price_range': (120, 850), 'margin': (0.15, 0.30), 'weight_kg': (15, 45)},
            'Chairs': {'price_range': (89, 699), 'margin': (0.18, 0.35), 'weight_kg': (8, 25)},
            'Shelving': {'price_range': (49, 350), 'margin': (0.20, 0.40), 'weight_kg': (5, 20)},
            'Tables': {'price_range': (79, 599), 'margin': (0.15, 0.32), 'weight_kg': (10, 35)},
        }
    },
    'Office Supplies': {
        'sub_categories': {
            'Paper': {'price_range': (4, 45), 'margin': (0.30, 0.50), 'weight_kg': (0.5, 5.0)},
            'Pens & Writing': {'price_range': (2, 35), 'margin': (0.45, 0.70), 'weight_kg': (0.05, 0.3)},
            'Binders & Filing': {'price_range': (3, 55), 'margin': (0.35, 0.60), 'weight_kg': (0.2, 2.0)},
            'Organizers': {'price_range': (8, 89), 'margin': (0.30, 0.55), 'weight_kg': (0.3, 3.0)},
        }
    },
    'Clothing': {
        'sub_categories': {
            'Mens Apparel': {'price_range': (19, 199), 'margin': (0.35, 0.60), 'weight_kg': (0.2, 1.5)},
            'Womens Apparel': {'price_range': (19, 249), 'margin': (0.35, 0.62), 'weight_kg': (0.2, 1.2)},
            'Footwear': {'price_range': (29, 189), 'margin': (0.30, 0.55), 'weight_kg': (0.5, 1.8)},
            'Accessories': {'price_range': (9, 79), 'margin': (0.45, 0.70), 'weight_kg': (0.05, 0.5)},
        }
    },
    'Home & Kitchen': {
        'sub_categories': {
            'Cookware': {'price_range': (15, 299), 'margin': (0.25, 0.50), 'weight_kg': (0.5, 5.0)},
            'Small Appliances': {'price_range': (25, 399), 'margin': (0.15, 0.35), 'weight_kg': (1.0, 8.0)},
            'Storage': {'price_range': (8, 89), 'margin': (0.35, 0.55), 'weight_kg': (0.3, 3.0)},
            'Decor': {'price_range': (12, 149), 'margin': (0.40, 0.65), 'weight_kg': (0.2, 4.0)},
        }
    },
}

SALES_CHANNELS = ['Online', 'In-Store', 'Phone', 'Marketplace']
CHANNEL_WEIGHTS = [0.45, 0.30, 0.08, 0.17]

PAYMENT_METHODS = ['Credit Card', 'Debit Card', 'PayPal', 'Bank Transfer', 'Cash', 'Gift Card']
PAYMENT_WEIGHTS = [0.35, 0.22, 0.18, 0.10, 0.08, 0.07]

SHIPPING_METHODS = ['Standard', 'Express', 'Next-Day', 'Free Shipping', 'Store Pickup']
SHIPPING_COSTS = {'Standard': (3.99, 9.99), 'Express': (9.99, 19.99), 'Next-Day': (14.99, 29.99),
                  'Free Shipping': (0, 0), 'Store Pickup': (0, 0)}
SHIPPING_WEIGHTS = [0.35, 0.20, 0.10, 0.25, 0.10]

CUSTOMER_SEGMENTS = ['Consumer', 'Corporate', 'Small Business', 'Home Office']
SEGMENT_WEIGHTS = [0.52, 0.20, 0.15, 0.13]

# ── Helper Functions ─────────────────────────────────────────────────

def generate_products(n_products=350):
    """Generate a realistic product catalog."""
    products = []
    pid = 1000
    
    brand_prefixes = {
        'Electronics': ['TechPro', 'DigiMax', 'NovaTech', 'ElectraWave', 'ByteGear', 'PixelForce'],
        'Furniture': ['CraftWood', 'UrbanLoft', 'OakHaven', 'ModernEdge', 'PrimeSeat'],
        'Office Supplies': ['OfficePro', 'WriteWell', 'DeskMate', 'PaperCraft', 'FileSmart'],
        'Clothing': ['UrbanThread', 'StyleCraft', 'ComfortFit', 'ActiveWear', 'ClassicLine'],
        'Home & Kitchen': ['HomeChef', 'KitchenAid Pro', 'CasaLux', 'NestWell', 'CookMaster'],
    }
    
    product_adj = ['Premium', 'Essential', 'Professional', 'Classic', 'Ultra', 'Compact',
                   'Advanced', 'Elite', 'Basic', 'Deluxe', 'Standard', 'Pro Series']
    
    for category, cat_info in CATEGORIES.items():
        for sub_cat, specs in cat_info['sub_categories'].items():
            n_in_subcat = random.randint(8, 18)
            for _ in range(n_in_subcat):
                pid += 1
                brand = random.choice(brand_prefixes[category])
                adj = random.choice(product_adj)
                base_price = round(random.uniform(*specs['price_range']), 2)
                margin = round(random.uniform(*specs['margin']), 3)
                cost = round(base_price * (1 - margin), 2)
                weight = round(random.uniform(*specs['weight_kg']), 2)
                
                products.append({
                    'product_id': f'PRD-{pid}',
                    'product_name': f'{brand} {adj} {sub_cat.rstrip("s") if sub_cat.endswith("s") else sub_cat}',
                    'category': category,
                    'sub_category': sub_cat,
                    'unit_price': base_price,
                    'unit_cost': cost,
                    'weight_kg': weight,
                    'brand': brand,
                })
                
                if len(products) >= n_products:
                    break
            if len(products) >= n_products:
                break
        if len(products) >= n_products:
            break
    
    return pd.DataFrame(products)


def generate_customers(n_customers=8000):
    """Generate realistic customer base."""
    first_names_m = ['James', 'Robert', 'Michael', 'David', 'William', 'John', 'Richard',
                     'Thomas', 'Daniel', 'Matthew', 'Anthony', 'Christopher', 'Joseph',
                     'Andrew', 'Steven', 'Kevin', 'Brian', 'Timothy', 'Ryan', 'Jason',
                     'Jeffrey', 'Gary', 'Eric', 'Stephen', 'Jacob', 'Nicholas', 'Jonathan',
                     'Aaron', 'Brandon', 'Samuel', 'Benjamin', 'Patrick', 'Alexander', 'Jack',
                     'Dennis', 'Jerry', 'Tyler', 'Nathan', 'Peter', 'Adam', 'Jose', 'Carlos',
                     'Marcus', 'Derek', 'Travis', 'Dylan', 'Ethan', 'Logan', 'Mason', 'Luke']
    
    first_names_f = ['Mary', 'Jennifer', 'Linda', 'Elizabeth', 'Barbara', 'Susan', 'Jessica',
                     'Sarah', 'Karen', 'Nancy', 'Lisa', 'Margaret', 'Betty', 'Dorothy',
                     'Sandra', 'Ashley', 'Kimberly', 'Emily', 'Donna', 'Michelle', 'Carol',
                     'Amanda', 'Melissa', 'Deborah', 'Stephanie', 'Rebecca', 'Laura', 'Helen',
                     'Sharon', 'Cynthia', 'Angela', 'Anna', 'Brenda', 'Rachel', 'Katherine',
                     'Nicole', 'Samantha', 'Christine', 'Catherine', 'Heather', 'Maria',
                     'Diana', 'Olivia', 'Emma', 'Sophia', 'Isabella', 'Mia', 'Charlotte',
                     'Amelia', 'Harper']
    
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller',
                  'Davis', 'Rodriguez', 'Martinez', 'Anderson', 'Taylor', 'Thomas', 'Moore',
                  'Jackson', 'Martin', 'Lee', 'Thompson', 'White', 'Harris', 'Clark', 'Lewis',
                  'Robinson', 'Walker', 'Hall', 'Allen', 'Young', 'King', 'Wright', 'Scott',
                  'Green', 'Baker', 'Adams', 'Nelson', 'Hill', 'Campbell', 'Mitchell',
                  'Roberts', 'Carter', 'Phillips', 'Evans', 'Turner', 'Torres', 'Parker',
                  'Collins', 'Edwards', 'Stewart', 'Morris', 'Nguyen', 'Murphy', 'Rivera',
                  'Cook', 'Rogers', 'Morgan', 'Peterson', 'Cooper', 'Reed', 'Bailey', 'Bell',
                  'Gomez', 'Kelly', 'Howard', 'Ward', 'Cox', 'Diaz', 'Richardson', 'Wood',
                  'Watson', 'Brooks', 'Bennett', 'Gray', 'James', 'Reyes', 'Cruz', 'Hughes',
                  'Price', 'Myers', 'Long', 'Foster', 'Sanders', 'Ross', 'Sullivan', 'Powell']
    
    customers = []
    for i in range(1, n_customers + 1):
        gender = random.choice(['M', 'F'])
        first = random.choice(first_names_m if gender == 'M' else first_names_f)
        last = random.choice(last_names)
        
        # pick region, state, city
        region = random.choices(list(REGIONS.keys()), weights=list(REGION_WEIGHTS.values()))[0]
        state = random.choice(REGIONS[region]['states'])
        city = random.choice(REGIONS[region]['cities'][state])
        
        segment = random.choices(CUSTOMER_SEGMENTS, weights=SEGMENT_WEIGHTS)[0]
        
        # registration date (some early, some recent)
        reg_start = datetime(2021, 1, 1)
        reg_end = datetime(2024, 6, 30)
        reg_date = reg_start + timedelta(days=random.randint(0, (reg_end - reg_start).days))
        
        age = random.randint(18, 72)
        
        customers.append({
            'customer_id': f'CUST-{i:05d}',
            'first_name': first,
            'last_name': last,
            'email': f'{first.lower()}.{last.lower()}{random.randint(1,999)}@{"gmail.com" if random.random() < 0.4 else "yahoo.com" if random.random() < 0.3 else "outlook.com"}',
            'gender': gender,
            'age': age,
            'segment': segment,
            'region': region,
            'state': state,
            'city': city,
            'registration_date': reg_date.strftime('%Y-%m-%d'),
        })
    
    return pd.DataFrame(customers)


def generate_orders_and_items(customers_df, products_df, n_orders=38000):
    """
    Generate orders and order items.
    Each order has 1-6 items, producing 100K+ order_items rows.
    """
    orders = []
    order_items = []
    
    customer_ids = customers_df['customer_id'].tolist()
    product_rows = products_df.to_dict('records')
    
    # weight customers: some buy more frequently (power law)
    cust_weights = np.random.pareto(a=1.5, size=len(customer_ids))
    cust_weights = cust_weights / cust_weights.sum()
    
    order_date_start = datetime(2022, 1, 1)
    order_date_end = datetime(2024, 12, 31)
    total_days = (order_date_end - order_date_start).days
    
    # seasonality: higher sales in Nov-Dec, back-to-school Aug, slight dip in Jan-Feb
    month_multipliers = {
        1: 0.75, 2: 0.70, 3: 0.85, 4: 0.90, 5: 0.95, 6: 1.00,
        7: 1.05, 8: 1.15, 9: 1.00, 10: 1.05, 11: 1.35, 12: 1.50,
    }
    
    # year-over-year growth factor
    year_growth = {2022: 1.0, 2023: 1.12, 2024: 1.22}
    
    item_id_counter = 1
    
    for oid in range(1, n_orders + 1):
        # pick date with seasonality
        while True:
            day_offset = random.randint(0, total_days)
            order_date = order_date_start + timedelta(days=day_offset)
            month_mult = month_multipliers[order_date.month]
            yr_mult = year_growth.get(order_date.year, 1.0)
            if random.random() < (month_mult * yr_mult) / 2.0:
                break
        
        cust_id = np.random.choice(customer_ids, p=cust_weights)
        channel = random.choices(SALES_CHANNELS, weights=CHANNEL_WEIGHTS)[0]
        payment = random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS)[0]
        shipping = random.choices(SHIPPING_METHODS, weights=SHIPPING_WEIGHTS)[0]
        
        ship_cost_range = SHIPPING_COSTS[shipping]
        shipping_cost = round(random.uniform(*ship_cost_range), 2)
        
        # number of items per order: mostly 1-3, sometimes more
        n_items = random.choices([1, 2, 3, 4, 5, 6], weights=[0.35, 0.30, 0.18, 0.10, 0.05, 0.02])[0]
        
        # order status
        if order_date > datetime(2024, 12, 15):
            status = random.choices(['Shipped', 'Processing', 'Pending'],
                                     weights=[0.3, 0.4, 0.3])[0]
        elif order_date > datetime(2024, 11, 25):
            status = random.choices(['Delivered', 'Shipped', 'Processing'],
                                     weights=[0.6, 0.3, 0.1])[0]
        else:
            status = random.choices(['Delivered', 'Returned', 'Cancelled'],
                                     weights=[0.92, 0.05, 0.03])[0]
        
        order_id = f'ORD-{oid:06d}'
        
        # discount - some orders have discounts
        has_discount = random.random() < 0.30
        if has_discount:
            discount_pct = random.choices([5, 10, 15, 20, 25, 30],
                                           weights=[0.30, 0.30, 0.20, 0.10, 0.05, 0.05])[0]
        else:
            discount_pct = 0
        
        order_total = 0
        order_item_list = random.sample(product_rows, min(n_items, len(product_rows)))
        
        for prod in order_item_list:
            qty = random.choices([1, 2, 3, 4, 5],
                                  weights=[0.55, 0.25, 0.12, 0.05, 0.03])[0]
            unit_price = prod['unit_price']
            # slight price variation (+/- 5%) to simulate promotions
            price_var = round(unit_price * random.uniform(0.95, 1.05), 2)
            
            discount_amount = round(price_var * qty * (discount_pct / 100), 2)
            line_total = round(price_var * qty - discount_amount, 2)
            cost_total = round(prod['unit_cost'] * qty, 2)
            profit = round(line_total - cost_total, 2)
            
            order_items.append({
                'order_item_id': item_id_counter,
                'order_id': order_id,
                'product_id': prod['product_id'],
                'quantity': qty,
                'unit_price': price_var,
                'discount_pct': discount_pct,
                'discount_amount': discount_amount,
                'line_total': line_total,
                'cost': cost_total,
                'profit': profit,
            })
            item_id_counter += 1
            order_total += line_total
        
        orders.append({
            'order_id': order_id,
            'customer_id': cust_id,
            'order_date': order_date.strftime('%Y-%m-%d'),
            'status': status,
            'sales_channel': channel,
            'payment_method': payment,
            'shipping_method': shipping,
            'shipping_cost': shipping_cost,
            'order_total': round(order_total, 2),
        })
        
        if oid % 5000 == 0:
            print(f'  Generated {oid}/{n_orders} orders...')
    
    return pd.DataFrame(orders), pd.DataFrame(order_items)


def inject_data_quality_issues(orders_df, items_df, customers_df):
    """
    Inject realistic data quality issues:
    - Missing values in certain columns
    - A few duplicate rows
    - Some inconsistencies
    """
    n_orders = len(orders_df)
    n_items = len(items_df)
    n_customers = len(customers_df)
    
    # Missing emails (~2% of customers)
    mask = np.random.random(n_customers) < 0.02
    customers_df.loc[mask, 'email'] = np.nan
    
    # Missing age (~3% of customers)
    mask = np.random.random(n_customers) < 0.03
    customers_df.loc[mask, 'age'] = np.nan
    
    # Missing shipping cost (~1.5%)
    mask = np.random.random(n_orders) < 0.015
    orders_df.loc[mask, 'shipping_cost'] = np.nan
    
    # Missing payment method (~0.8%)
    mask = np.random.random(n_orders) < 0.008
    orders_df.loc[mask, 'payment_method'] = np.nan
    
    # Add ~150 duplicate order items (same order_item_id repeated)
    dup_indices = np.random.choice(n_items, size=150, replace=False)
    duplicates = items_df.iloc[dup_indices].copy()
    items_df = pd.concat([items_df, duplicates], ignore_index=True)
    
    # Add ~30 duplicate customer rows
    dup_cust = np.random.choice(n_customers, size=30, replace=False)
    cust_dups = customers_df.iloc[dup_cust].copy()
    customers_df = pd.concat([customers_df, cust_dups], ignore_index=True)
    
    print(f'  Injected missing values and {len(duplicates)} duplicate item rows, {len(cust_dups)} duplicate customer rows')
    
    return orders_df, items_df, customers_df


def generate_sales_targets():
    """Generate monthly sales targets by region for 2022-2024."""
    targets = []
    base_targets = {'West': 420000, 'East': 395000, 'South': 350000, 'Central': 280000}
    
    for year in [2022, 2023, 2024]:
        for month in range(1, 13):
            for region, base in base_targets.items():
                # growth and seasonality
                growth = 1 + (year - 2022) * 0.10
                seasonal = {1: 0.80, 2: 0.75, 3: 0.90, 4: 0.95, 5: 1.0, 6: 1.05,
                           7: 1.08, 8: 1.12, 9: 1.0, 10: 1.05, 11: 1.30, 12: 1.45}
                target = round(base * growth * seasonal[month] + random.uniform(-15000, 15000), 2)
                targets.append({
                    'year': year,
                    'month': month,
                    'region': region,
                    'sales_target': target,
                })
    
    return pd.DataFrame(targets)


# ── Main ─────────────────────────────────────────────────────────────

if __name__ == '__main__':
    print('=' * 60)
    print('NovaMart Sales Dataset Generator')
    print('=' * 60)
    
    print('\n[1/5] Generating product catalog...')
    products_df = generate_products(350)
    print(f'  {len(products_df)} products created across {products_df["category"].nunique()} categories')
    
    print('\n[2/5] Generating customer base...')
    customers_df = generate_customers(8000)
    print(f'  {len(customers_df)} customers created')
    
    print('\n[3/5] Generating orders and order items...')
    orders_df, items_df = generate_orders_and_items(customers_df, products_df, n_orders=46000)
    print(f'  {len(orders_df)} orders, {len(items_df)} order items generated')
    
    print('\n[4/5] Injecting data quality issues...')
    orders_df, items_df, customers_df = inject_data_quality_issues(orders_df, items_df, customers_df)
    
    print('\n[5/5] Generating sales targets...')
    targets_df = generate_sales_targets()
    print(f'  {len(targets_df)} monthly targets generated')
    
    # Save raw data
    products_df.to_csv(os.path.join(OUTPUT_DIR, 'products.csv'), index=False)
    customers_df.to_csv(os.path.join(OUTPUT_DIR, 'customers.csv'), index=False)
    orders_df.to_csv(os.path.join(OUTPUT_DIR, 'orders.csv'), index=False)
    items_df.to_csv(os.path.join(OUTPUT_DIR, 'order_items.csv'), index=False)
    targets_df.to_csv(os.path.join(OUTPUT_DIR, 'sales_targets.csv'), index=False)
    
    print('\n' + '=' * 60)
    print('Dataset Summary:')
    print(f'  Products:     {len(products_df):,} rows')
    print(f'  Customers:    {len(customers_df):,} rows')
    print(f'  Orders:       {len(orders_df):,} rows')
    print(f'  Order Items:  {len(items_df):,} rows')
    print(f'  Targets:      {len(targets_df):,} rows')
    print(f'\nAll files saved to: {OUTPUT_DIR}/')
    print('=' * 60)
