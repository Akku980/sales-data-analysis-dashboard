"""
Dashboard Preview Generator
----------------------------
Creates publication-quality dashboard preview images using matplotlib.
These serve as screenshots for the README and as design reference for
the Power BI implementation.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.gridspec import GridSpec
import matplotlib.patches as mpatches
import warnings
import os

warnings.filterwarnings('ignore')

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'cleaned')
IMG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'images')
os.makedirs(IMG_DIR, exist_ok=True)

# Load data
customers = pd.read_csv(os.path.join(DATA_DIR, 'customers_cleaned.csv'))
products = pd.read_csv(os.path.join(DATA_DIR, 'products_cleaned.csv'))
orders = pd.read_csv(os.path.join(DATA_DIR, 'orders_cleaned.csv'), parse_dates=['order_date'])
items = pd.read_csv(os.path.join(DATA_DIR, 'order_items_cleaned.csv'))

# Merge for analysis
merged = items.merge(orders[['order_id', 'customer_id', 'order_date', 'status', 'sales_channel']],
                     on='order_id')
merged = merged.merge(products[['product_id', 'category', 'sub_category', 'brand']], on='product_id')
merged = merged.merge(customers[['customer_id', 'segment', 'region', 'state', 'city', 'gender', 'age']],
                      on='customer_id')

# Filter out cancelled orders
active = merged[merged['status'] != 'Cancelled'].copy()

# Color palette
COLORS = {
    'primary': '#1B3A5C',
    'accent': '#2196F3',
    'success': '#4CAF50',
    'warning': '#FF9800',
    'danger': '#E91E63',
    'dark': '#263238',
    'light': '#ECEFF1',
    'bg': '#F5F7FA',
    'categories': ['#1B3A5C', '#2196F3', '#4CAF50', '#FF9800', '#E91E63'],
    'regions': ['#1565C0', '#2E7D32', '#E65100', '#6A1B9A'],
    'gradient': ['#0D47A1', '#1565C0', '#1976D2', '#1E88E5', '#2196F3', '#42A5F5'],
}

def format_currency(x, p):
    if abs(x) >= 1e6:
        return f'${x/1e6:.1f}M'
    elif abs(x) >= 1e3:
        return f'${x/1e3:.0f}K'
    return f'${x:.0f}'

def format_number(x, p):
    if abs(x) >= 1e3:
        return f'{x/1e3:.1f}K'
    return f'{x:.0f}'


# ═══════════════════════════════════════════════════════════════
# PAGE 1: EXECUTIVE OVERVIEW
# ═══════════════════════════════════════════════════════════════
def create_executive_overview():
    fig = plt.figure(figsize=(16, 10), facecolor=COLORS['bg'])
    fig.suptitle('NovaMart Sales Dashboard - Executive Overview', 
                 fontsize=18, fontweight='bold', color=COLORS['dark'], y=0.98)
    
    gs = GridSpec(3, 4, figure=fig, hspace=0.45, wspace=0.35,
                  left=0.06, right=0.96, top=0.92, bottom=0.06)
    
    # KPI Cards
    total_rev = active['line_total'].sum()
    total_profit = active['profit'].sum()
    total_orders = active['order_id'].nunique()
    avg_order = active.groupby('order_id')['line_total'].sum().mean()
    profit_margin = total_profit / total_rev * 100
    total_customers = active['customer_id'].nunique()
    
    kpi_data = [
        ('Total Revenue', f'${total_rev:,.0f}', COLORS['primary']),
        ('Total Profit', f'${total_profit:,.0f}', COLORS['success']),
        ('Profit Margin', f'{profit_margin:.1f}%', COLORS['accent']),
        ('Total Orders', f'{total_orders:,}', COLORS['warning']),
    ]
    
    for i, (label, value, color) in enumerate(kpi_data):
        ax = fig.add_subplot(gs[0, i])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.add_patch(plt.Rectangle((0.05, 0.05), 0.9, 0.9, fill=True,
                                    facecolor='white', edgecolor=color, linewidth=2.5,
                                    transform=ax.transAxes, zorder=1))
        ax.text(0.5, 0.65, value, fontsize=16, fontweight='bold', color=color,
                ha='center', va='center', transform=ax.transAxes, zorder=2)
        ax.text(0.5, 0.30, label, fontsize=10, color='#666', ha='center', 
                va='center', transform=ax.transAxes, zorder=2)
        ax.axis('off')
    
    # Monthly Revenue Trend
    ax1 = fig.add_subplot(gs[1, :3])
    monthly = active.groupby(active['order_date'].dt.to_period('M'))['line_total'].sum()
    monthly.index = monthly.index.to_timestamp()
    ax1.fill_between(monthly.index, monthly.values, alpha=0.15, color=COLORS['accent'])
    ax1.plot(monthly.index, monthly.values, color=COLORS['accent'], linewidth=2.2)
    ax1.set_title('Monthly Revenue Trend', fontsize=12, fontweight='bold', color=COLORS['dark'], pad=10)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax1.tick_params(axis='x', rotation=45)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.set_facecolor('white')
    
    # Revenue by Category (donut)
    ax2 = fig.add_subplot(gs[1, 3])
    cat_rev = active.groupby('category')['line_total'].sum().sort_values(ascending=False)
    wedges, texts, autotexts = ax2.pie(cat_rev.values, labels=None,
        autopct='%1.0f%%', colors=COLORS['categories'][:len(cat_rev)],
        pctdistance=0.78, wedgeprops=dict(width=0.4, edgecolor='white'))
    for t in autotexts:
        t.set_fontsize(7)
        t.set_color('white')
        t.set_fontweight('bold')
    ax2.legend(cat_rev.index, loc='lower center', fontsize=7, ncol=2,
               bbox_to_anchor=(0.5, -0.15), frameon=False)
    ax2.set_title('Revenue by Category', fontsize=11, fontweight='bold', color=COLORS['dark'])
    
    # Quarterly comparison
    ax3 = fig.add_subplot(gs[2, :2])
    active['quarter'] = active['order_date'].dt.quarter
    active['year'] = active['order_date'].dt.year
    quarterly = active.groupby(['year', 'quarter'])['line_total'].sum().reset_index()
    quarterly['label'] = quarterly.apply(lambda r: f"Q{int(r['quarter'])}", axis=1)
    
    years = sorted(quarterly['year'].unique())
    x = np.arange(4)
    width = 0.25
    for i, yr in enumerate(years):
        data = quarterly[quarterly['year'] == yr].sort_values('quarter')
        ax3.bar(x[:len(data)] + i * width, data['line_total'].values, width,
                label=str(yr), color=COLORS['gradient'][i * 2], alpha=0.85)
    
    ax3.set_xticks(x + width)
    ax3.set_xticklabels(['Q1', 'Q2', 'Q3', 'Q4'])
    ax3.set_title('Quarterly Revenue by Year', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax3.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax3.legend(fontsize=9)
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    ax3.set_facecolor('white')
    
    # Sales Channel
    ax4 = fig.add_subplot(gs[2, 2:])
    channel = active.groupby('sales_channel')['line_total'].sum().sort_values(ascending=True)
    bars = ax4.barh(channel.index, channel.values, color=COLORS['gradient'][:len(channel)], height=0.6)
    ax4.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax4.set_title('Revenue by Sales Channel', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)
    ax4.set_facecolor('white')
    
    fig.savefig(os.path.join(IMG_DIR, 'dashboard_preview.png'), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg'])
    plt.close()
    print('  Page 1: Executive Overview saved')


# ═══════════════════════════════════════════════════════════════
# PAGE 2: CUSTOMER ANALYTICS
# ═══════════════════════════════════════════════════════════════
def create_customer_analytics():
    fig = plt.figure(figsize=(16, 10), facecolor=COLORS['bg'])
    fig.suptitle('NovaMart Sales Dashboard - Customer Analytics',
                 fontsize=18, fontweight='bold', color=COLORS['dark'], y=0.98)
    
    gs = GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.35,
                  left=0.06, right=0.96, top=0.91, bottom=0.08)
    
    # Customer Segment Revenue
    ax1 = fig.add_subplot(gs[0, 0])
    seg = active.groupby('segment')['line_total'].sum().sort_values(ascending=True)
    ax1.barh(seg.index, seg.values, color=COLORS['categories'][:len(seg)], height=0.6)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax1.set_title('Revenue by Segment', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.set_facecolor('white')
    
    # Age Group Distribution
    ax2 = fig.add_subplot(gs[0, 1])
    active_with_age = active.copy()
    bins = [17, 24, 34, 44, 54, 64, 100]
    labels = ['18-24', '25-34', '35-44', '45-54', '55-64', '65+']
    active_with_age['age_group'] = pd.cut(active_with_age['age'], bins=bins, labels=labels)
    age_rev = active_with_age.groupby('age_group', observed=True)['line_total'].sum()
    ax2.bar(age_rev.index.astype(str), age_rev.values, color=COLORS['accent'], alpha=0.85)
    ax2.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax2.set_title('Revenue by Age Group', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax2.tick_params(axis='x', rotation=30)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.set_facecolor('white')
    
    # Repeat Customer Analysis
    ax3 = fig.add_subplot(gs[0, 2])
    order_counts = active.groupby('customer_id')['order_id'].nunique()
    repeat_labels = ['1 Order', '2-3', '4-6', '7-10', '10+']
    repeat_bins = [0, 1, 3, 6, 10, 999]
    repeat_dist = pd.cut(order_counts, bins=repeat_bins, labels=repeat_labels).value_counts().sort_index()
    colors_pie = ['#BBDEFB', '#64B5F6', '#2196F3', '#1565C0', '#0D47A1']
    ax3.pie(repeat_dist.values, labels=repeat_dist.index, autopct='%1.0f%%',
            colors=colors_pie, startangle=90,
            wedgeprops=dict(edgecolor='white', linewidth=1.5))
    ax3.set_title('Customer Order Frequency', fontsize=12, fontweight='bold', color=COLORS['dark'])
    
    # Gender Split
    ax4 = fig.add_subplot(gs[1, 0])
    gender_rev = active.groupby('gender')['line_total'].sum()
    gender_labels = {'M': 'Male', 'F': 'Female'}
    ax4.pie(gender_rev.values, labels=[gender_labels.get(g, g) for g in gender_rev.index],
            autopct='%1.1f%%', colors=[COLORS['accent'], COLORS['danger']],
            startangle=90, wedgeprops=dict(edgecolor='white', linewidth=2))
    ax4.set_title('Revenue by Gender', fontsize=12, fontweight='bold', color=COLORS['dark'])
    
    # Top 10 Customers
    ax5 = fig.add_subplot(gs[1, 1:])
    top_cust = active.groupby('customer_id')['line_total'].sum().nlargest(10).sort_values()
    cust_names = customers.set_index('customer_id')
    labels = [f"{cust_names.loc[cid, 'first_name']} {cust_names.loc[cid, 'last_name'][0]}." 
              if cid in cust_names.index else cid for cid in top_cust.index]
    ax5.barh(labels, top_cust.values, color=COLORS['gradient'][::-1][:len(top_cust)], height=0.65)
    ax5.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax5.set_title('Top 10 Customers by Lifetime Value', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax5.spines['top'].set_visible(False)
    ax5.spines['right'].set_visible(False)
    ax5.set_facecolor('white')
    
    fig.savefig(os.path.join(IMG_DIR, 'customer_analysis.png'), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg'])
    plt.close()
    print('  Page 2: Customer Analytics saved')


# ═══════════════════════════════════════════════════════════════
# PAGE 3: PRODUCT ANALYTICS
# ═══════════════════════════════════════════════════════════════
def create_product_analytics():
    fig = plt.figure(figsize=(16, 10), facecolor=COLORS['bg'])
    fig.suptitle('NovaMart Sales Dashboard - Product Analytics',
                 fontsize=18, fontweight='bold', color=COLORS['dark'], y=0.98)
    
    gs = GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35,
                  left=0.06, right=0.96, top=0.91, bottom=0.08)
    
    # Category Performance
    ax1 = fig.add_subplot(gs[0, 0])
    cat_perf = active.groupby('category').agg(
        revenue=('line_total', 'sum'),
        profit=('profit', 'sum')
    ).sort_values('revenue', ascending=True)
    
    y_pos = np.arange(len(cat_perf))
    ax1.barh(y_pos - 0.15, cat_perf['revenue'], 0.3, label='Revenue', color=COLORS['accent'])
    ax1.barh(y_pos + 0.15, cat_perf['profit'], 0.3, label='Profit', color=COLORS['success'])
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(cat_perf.index, fontsize=9)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax1.legend(fontsize=8, loc='lower right')
    ax1.set_title('Category Performance', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.set_facecolor('white')
    
    # Top 10 Products
    ax2 = fig.add_subplot(gs[0, 1:])
    top_prods = active.groupby(['product_id']).agg(
        revenue=('line_total', 'sum'),
        units=('quantity', 'sum')
    ).nlargest(10, 'revenue')
    prod_names = products.set_index('product_id')['product_name']
    top_prods['name'] = top_prods.index.map(lambda x: prod_names.get(x, x)[:30])
    top_prods = top_prods.sort_values('revenue')
    
    ax2.barh(top_prods['name'], top_prods['revenue'], color=COLORS['accent'], height=0.65)
    ax2.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax2.set_title('Top 10 Products by Revenue', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.set_facecolor('white')
    
    # Sub-category Revenue (top 10)
    ax3 = fig.add_subplot(gs[1, 0:2])
    subcat = active.groupby('sub_category')['line_total'].sum().nlargest(10).sort_values()
    ax3.barh(subcat.index, subcat.values, color=COLORS['gradient'][::-1][:len(subcat)], height=0.6)
    ax3.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax3.set_title('Top Sub-Categories by Revenue', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    ax3.set_facecolor('white')
    
    # Profit Margin by Category
    ax4 = fig.add_subplot(gs[1, 2])
    cat_margin = active.groupby('category').apply(
        lambda x: x['profit'].sum() / x['line_total'].sum() * 100
    ).sort_values()
    colors_margin = [COLORS['danger'] if v < 15 else COLORS['warning'] if v < 25 else COLORS['success'] 
                     for v in cat_margin.values]
    ax4.barh(cat_margin.index, cat_margin.values, color=colors_margin, height=0.5)
    ax4.set_xlabel('Profit Margin %')
    ax4.set_title('Profit Margin by Category', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)
    ax4.set_facecolor('white')
    for i, v in enumerate(cat_margin.values):
        ax4.text(v + 0.3, i, f'{v:.1f}%', va='center', fontsize=9, color=COLORS['dark'])
    
    fig.savefig(os.path.join(IMG_DIR, 'product_analysis.png'), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg'])
    plt.close()
    print('  Page 3: Product Analytics saved')


# ═══════════════════════════════════════════════════════════════
# PAGE 4: REGIONAL ANALYTICS
# ═══════════════════════════════════════════════════════════════
def create_regional_analytics():
    fig = plt.figure(figsize=(16, 10), facecolor=COLORS['bg'])
    fig.suptitle('NovaMart Sales Dashboard - Regional Performance',
                 fontsize=18, fontweight='bold', color=COLORS['dark'], y=0.98)
    
    gs = GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.3,
                  left=0.06, right=0.96, top=0.91, bottom=0.08)
    
    # Revenue by Region
    ax1 = fig.add_subplot(gs[0, 0])
    reg_rev = active.groupby('region')['line_total'].sum().sort_values(ascending=False)
    bars = ax1.bar(reg_rev.index, reg_rev.values, color=COLORS['regions'][:len(reg_rev)], width=0.6)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax1.set_title('Revenue by Region', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.set_facecolor('white')
    for bar, val in zip(bars, reg_rev.values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + reg_rev.max()*0.01,
                f'${val/1e6:.1f}M', ha='center', fontsize=9, fontweight='bold', color=COLORS['dark'])
    
    # Top 10 States
    ax2 = fig.add_subplot(gs[0, 1])
    state_rev = active.groupby('state')['line_total'].sum().nlargest(10).sort_values()
    ax2.barh(state_rev.index, state_rev.values, color=COLORS['accent'], height=0.65)
    ax2.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax2.set_title('Top 10 States by Revenue', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.set_facecolor('white')
    
    # Monthly Trend by Region
    ax3 = fig.add_subplot(gs[1, :])
    monthly_reg = active.groupby([active['order_date'].dt.to_period('M'), 'region'])['line_total'].sum()
    monthly_reg = monthly_reg.reset_index()
    monthly_reg['order_date'] = monthly_reg['order_date'].dt.to_timestamp()
    
    for i, region in enumerate(sorted(active['region'].unique())):
        data = monthly_reg[monthly_reg['region'] == region]
        ax3.plot(data['order_date'], data['line_total'], label=region,
                 color=COLORS['regions'][i], linewidth=1.8, alpha=0.85)
    
    ax3.set_title('Monthly Revenue by Region', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax3.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax3.legend(fontsize=10, loc='upper left')
    ax3.tick_params(axis='x', rotation=45)
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    ax3.set_facecolor('white')
    
    fig.savefig(os.path.join(IMG_DIR, 'regional_analysis.png'), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg'])
    plt.close()
    print('  Page 4: Regional Analytics saved')


# ═══════════════════════════════════════════════════════════════
# PAGE 5: BUSINESS INSIGHTS
# ═══════════════════════════════════════════════════════════════
def create_business_insights():
    fig = plt.figure(figsize=(16, 10), facecolor=COLORS['bg'])
    fig.suptitle('NovaMart Sales Dashboard - Business Insights & Recommendations',
                 fontsize=18, fontweight='bold', color=COLORS['dark'], y=0.98)
    
    gs = GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.3,
                  left=0.06, right=0.96, top=0.91, bottom=0.08)
    
    # Discount Impact
    ax1 = fig.add_subplot(gs[0, 0])
    disc_impact = active.groupby(
        pd.cut(active['discount_pct'], bins=[-1, 0, 10, 20, 100],
               labels=['No Discount', '1-10%', '11-20%', '21%+'])
    ).agg(
        revenue=('line_total', 'sum'),
        margin=('profit', lambda x: x.sum() / active.loc[x.index, 'line_total'].sum() * 100)
    )
    
    x = np.arange(len(disc_impact))
    ax1_twin = ax1.twinx()
    ax1.bar(x, disc_impact['revenue'], color=COLORS['accent'], alpha=0.7, width=0.5, label='Revenue')
    ax1_twin.plot(x, disc_impact['margin'], color=COLORS['danger'], marker='o', linewidth=2, label='Margin %')
    ax1.set_xticks(x)
    ax1.set_xticklabels(disc_impact.index, fontsize=9)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax1_twin.set_ylabel('Margin %', color=COLORS['danger'])
    ax1.set_title('Discount Impact Analysis', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax1.spines['top'].set_visible(False)
    ax1.set_facecolor('white')
    
    # Seasonal Pattern
    ax2 = fig.add_subplot(gs[0, 1])
    monthly_seasonal = active.groupby(active['order_date'].dt.month)['line_total'].sum()
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    colors_season = [COLORS['accent'] if v > monthly_seasonal.median() else '#B0BEC5' 
                     for v in monthly_seasonal.values]
    ax2.bar(month_names, monthly_seasonal.values, color=colors_season, width=0.65)
    ax2.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax2.set_title('Seasonal Revenue Pattern', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.set_facecolor('white')
    ax2.axhline(y=monthly_seasonal.median(), color=COLORS['danger'], linestyle='--', alpha=0.6, label='Median')
    ax2.legend(fontsize=8)
    
    # Channel Performance
    ax3 = fig.add_subplot(gs[1, 0])
    channel = active.groupby('sales_channel').agg(
        orders=('order_id', 'nunique'),
        revenue=('line_total', 'sum'),
        profit=('profit', 'sum')
    )
    channel['margin'] = (channel['profit'] / channel['revenue'] * 100).round(1)
    channel = channel.sort_values('revenue', ascending=True)
    
    ax3.barh(channel.index, channel['revenue'], color=COLORS['accent'], alpha=0.8, height=0.5)
    for i, (idx, row) in enumerate(channel.iterrows()):
        ax3.text(row['revenue'] + channel['revenue'].max() * 0.01, i,
                f'{row["margin"]:.1f}% margin', va='center', fontsize=8, color=COLORS['dark'])
    ax3.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax3.set_title('Channel Revenue & Margins', fontsize=12, fontweight='bold', color=COLORS['dark'])
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    ax3.set_facecolor('white')
    
    # Key Findings text box
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.axis('off')
    
    total_rev = active['line_total'].sum()
    top_cat = active.groupby('category')['line_total'].sum().idxmax()
    top_region = active.groupby('region')['line_total'].sum().idxmax()
    repeat_pct = (active.groupby('customer_id')['order_id'].nunique() > 1).mean() * 100
    
    insights = [
        f"Total Revenue: ${total_rev:,.0f}",
        f"Top Category: {top_cat}",
        f"Strongest Region: {top_region}",
        f"Repeat Customer Rate: {repeat_pct:.0f}%",
        f"",
        "KEY RECOMMENDATIONS:",
        f"1. Focus marketing on Q4 peak season",
        f"2. Reduce deep discounts (>20%) - margin erodes",
        f"3. Invest in customer retention programs",
        f"4. Expand {top_region} region success playbook",
        f"5. Review underperforming sub-categories",
    ]
    
    for i, text in enumerate(insights):
        weight = 'bold' if i < 4 or text.startswith('KEY') else 'normal'
        color = COLORS['dark'] if i < 4 or text.startswith('KEY') else '#444'
        size = 11 if text.startswith('KEY') else 10
        ax4.text(0.05, 0.92 - i * 0.085, text, fontsize=size, fontweight=weight,
                color=color, transform=ax4.transAxes, va='top')
    
    ax4.add_patch(plt.Rectangle((0.02, 0.02), 0.96, 0.96, fill=True,
                                facecolor='white', edgecolor=COLORS['primary'],
                                linewidth=1.5, transform=ax4.transAxes))
    ax4.set_title('Key Findings', fontsize=12, fontweight='bold', color=COLORS['dark'])
    
    fig.savefig(os.path.join(IMG_DIR, 'business_insights.png'), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg'])
    plt.close()
    print('  Page 5: Business Insights saved')


if __name__ == '__main__':
    print('Generating dashboard preview images...\n')
    create_executive_overview()
    create_customer_analytics()
    create_product_analytics()
    create_regional_analytics()
    create_business_insights()
    print(f'\nAll images saved to: {IMG_DIR}/')
