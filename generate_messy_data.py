import pandas as pd
import numpy as np
from faker import Faker
import random
import json
import string

fake = Faker()
random.seed(42)
np.random.seed(42)

# ------------------------------------------------------------
# 1. Generate sales_2024.csv (messy)
# ------------------------------------------------------------
n_sales = 500
sales_data = []

for i in range(n_sales):
    order_id = f"ORD-{random.randint(1000, 1500)}"  # duplicates possible
    if random.random() < 0.3:
        cust_id = random.randint(1000, 2000)
    else:
        cust_id = fake.uuid4()[:8].upper()
    product_id = f"P-{random.randint(1, 50)}"
    amount = round(random.uniform(10, 5000), 2)
    if random.random() < 0.4:
        amount_str = f"${amount:,.2f}"
    else:
        amount_str = f"€{amount:,.2f}".replace('.', ',')
    date = fake.date_between(start_date='-1y', end_date='today')
    if random.random() < 0.5:
        date_str = date.strftime('%m/%d/%Y')
    else:
        date_str = date.strftime('%d/%m/%Y')
    discount = random.choice([0, 5, 10, 15, None]) if random.random() > 0.1 else None
    cust_name = fake.name() if random.random() > 0.05 else None
    sales_data.append({
        'Order_ID': order_id,
        'Customer_ID': cust_id,
        'Product_ID': product_id,
        'Sales_Amount': amount_str,
        'Sale_Date': date_str,
        'Discount_Percent': discount,
        'Customer_Name': cust_name
    })

# Add duplicates
duplicate_rows = []
for _ in range(30):
    orig = random.choice(sales_data)
    dup = orig.copy()
    if orig['Customer_Name']:
        dup['Customer_Name'] = orig['Customer_Name'] + random.choice(['', ' ', ' Jr.', ' Sr.'])
    duplicate_rows.append(dup)
sales_data.extend(duplicate_rows)
random.shuffle(sales_data)

df_sales = pd.DataFrame(sales_data)
df_sales.to_csv('sales_2024.csv', index=False, encoding='utf-8')
print("sales_2024.csv generated.")

# ------------------------------------------------------------
# 2. Generate customers.xlsx (messy)
# ------------------------------------------------------------
n_customers = 200
customers = []
for i in range(n_customers):
    if random.random() < 0.6:
        cust_id = random.randint(1000, 2000)
    else:
        cust_id = fake.uuid4()[:8].upper()
    name = fake.name()
    if random.random() < 0.3:
        name = name.replace('e', 'é')
    if random.random() < 0.2:
        name = name.replace('n', 'ñ')
    address = fake.address().replace('\n', ', ')
    if random.random() < 0.2:
        address = address.upper()
    postal = fake.postcode() if random.random() > 0.1 else None
    customers.append({
        'customer_id': cust_id,
        'name': name,
        'address': address,
        'postal_code': postal
    })
    if i % 50 == 0:   # duplicate entries
        customers.append({
            'customer_id': random.randint(1000, 2000),
            'name': name,
            'address': address,
            'postal_code': postal
        })

df_customers = pd.DataFrame(customers)
df_customers.to_excel('customers.xlsx', index=False, engine='openpyxl')
print("customers.xlsx generated.")

# ------------------------------------------------------------
# 3. Generate products.json (nested, messy)
# ------------------------------------------------------------
products = []
for i in range(1, 51):
    product_id = f"P-{i}"
    name = fake.word().capitalize() + " " + fake.word().capitalize()
    category = random.choice(['Electronics', 'Clothing', 'Home', 'Sports', None])
    price = round(random.uniform(5, 500), 2)
    price_str = f"{price:,.2f}"
    products.append({
        "product": {
            "id": product_id,
            "name": name,
            "category": category,
            "price": price_str
        }
    })
for p in products[:10]:
    p["product"]["details"] = {"color": random.choice(["red", "blue", "green"]), "size": random.choice(["S", "M", "L"])}

with open('products.json', 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2)
print("products.json generated.")
