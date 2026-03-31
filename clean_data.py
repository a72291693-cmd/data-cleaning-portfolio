import pandas as pd
import numpy as np
import json
import re
from unicodedata import normalize
from fuzzywuzzy import fuzz   # optional, can be removed
import chardet

# ------------------------------------------------------------
# Load data
# ------------------------------------------------------------
# Detect encoding for sales CSV
with open('sales_2024.csv', 'rb') as f:
    result = chardet.detect(f.read(10000))
    enc = result['encoding']
df_sales = pd.read_csv('sales_2024.csv', encoding=enc)
df_customers = pd.read_excel('customers.xlsx', engine='openpyxl')
with open('products.json', 'r', encoding='utf-8') as f:
    products_raw = json.load(f)

print("Data loaded.")

# ------------------------------------------------------------
# Clean sales dataframe
# ------------------------------------------------------------
df_sales.columns = df_sales.columns.str.strip().str.lower().str.replace(' ', '_')

def parse_mixed_date(date_str):
    for fmt in ('%m/%d/%Y', '%d/%m/%Y'):
        try:
            return pd.to_datetime(date_str, format=fmt)
        except:
            continue
    return pd.NaT

df_sales['sale_date'] = df_sales['sale_date'].astype(str).apply(parse_mixed_date)
df_sales = df_sales.dropna(subset=['sale_date'])

def clean_currency(amount):
    if pd.isna(amount):
        return np.nan
    amount = str(amount).replace('$', '').replace('€', '').replace(',', '')
    if ',' in amount and '.' not in amount:
        amount = amount.replace(',', '.')
    try:
        return float(amount)
    except:
        return np.nan

df_sales['sales_amount'] = df_sales['sales_amount'].apply(clean_currency)
df_sales = df_sales.dropna(subset=['sales_amount'])

df_sales['discount_percent'] = df_sales['discount_percent'].fillna(0)
df_sales['customer_id'] = df_sales['customer_id'].astype(str)
df_sales = df_sales.drop_duplicates(subset=['order_id'], keep='first')
df_sales['customer_name'] = df_sales['customer_name'].fillna('Unknown').str.strip()

# ------------------------------------------------------------
# Clean customers dataframe
# ------------------------------------------------------------
df_customers.columns = df_customers.columns.str.strip().str.lower()
df_customers['name'] = df_customers['name'].apply(lambda x: normalize('NFKD', str(x)).encode('ascii', 'ignore').decode('ascii'))
df_customers['address'] = df_customers['address'].str.title()
df_customers['postal_code'] = df_customers['postal_code'].fillna('N/A').astype(str)
df_customers = df_customers.drop_duplicates(subset=['name', 'address'], keep='first')
df_customers['customer_id'] = df_customers['customer_id'].astype(str)

# ------------------------------------------------------------
# Clean products JSON -> flatten
# ------------------------------------------------------------
products_flat = []
for p in products_raw:
    prod = p['product']
    flat = {
        'product_id': prod.get('id'),
        'product_name': prod.get('name'),
        'category': prod.get('category'),
        'price': prod.get('price')
    }
    if flat['price']:
        flat['price'] = float(flat['price'].replace(',', ''))
    else:
        flat['price'] = np.nan
    flat['category'] = flat['category'] if pd.notna(flat['category']) else 'Other'
    products_flat.append(flat)

df_products = pd.DataFrame(products_flat)
df_products['product_id'] = df_products['product_id'].astype(str)

# ------------------------------------------------------------
# Merge all datasets
# ------------------------------------------------------------
df_master = df_sales.merge(df_customers, on='customer_id', how='left', suffixes=('', '_cust'))
df_master = df_master.merge(df_products, on='product_id', how='left')
df_master['name'] = df_master['name'].fillna('Unknown Customer')
df_master['address'] = df_master['address'].fillna('Unknown')
df_master['postal_code'] = df_master['postal_code'].fillna('N/A')

# ------------------------------------------------------------
# Outlier detection
# ------------------------------------------------------------
Q1 = df_master['sales_amount'].quantile(0.25)
Q3 = df_master['sales_amount'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR
df_master['outlier_flag'] = (df_master['sales_amount'] < lower_bound) | (df_master['sales_amount'] > upper_bound)

# ------------------------------------------------------------
# Save cleaned dataset
# ------------------------------------------------------------
df_master.to_csv('master_sales_clean.csv', index=False)
print("Cleaned master dataset saved as 'master_sales_clean.csv'")

# ------------------------------------------------------------
# Improved Data Quality Report
# ------------------------------------------------------------
# Before any cleaning, record raw sales rows (from original CSV)
raw_sales_count = len(pd.read_csv('sales_2024.csv', encoding=enc))

# Count rows after date & amount cleaning, but before duplicate removal
after_date_clean = len(df_sales)   # at this point duplicates not yet removed

# Now remove duplicates and track how many were dropped
df_sales = df_sales.drop_duplicates(subset=['order_id'], keep='first')
duplicates_dropped = after_date_clean - len(df_sales)

# After merging, we have the final master rows
final_rows = len(df_master)

# Outliers count (already computed)
outliers = df_master['outlier_flag'].sum()

# Additional stats: how many customers were not matched?
unmatched_customers = df_master[df_master['name'] == 'Unknown Customer'].shape[0]

report = {
    'Raw sales rows (original CSV)': raw_sales_count,
    'After date & amount cleaning': after_date_clean,
    'Duplicates removed': duplicates_dropped,
    'Sales rows after duplicate removal': len(df_sales),
    'Final master rows (after merges)': final_rows,
    'Customers not matched (placeholders)': unmatched_customers,
    'Outliers detected': outliers
}

print("\n--- Data Quality Report ---")
for k, v in report.items():
    print(f"{k}: {v}")
# After merging, count missing matches
missing_customer = df_master['name'].eq('Unknown Customer').sum()
missing_product = df_master['product_name'].isna().sum()

print(f"Rows removed due to date/currency errors: {raw_sales_count - after_date_clean}")
print(f"Sales with missing customer match: {missing_customer}")
print(f"Sales with missing product match: {missing_product}")
