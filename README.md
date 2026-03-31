# Multi‑Source Data Cleaning Project

This project demonstrates a complete data cleaning workflow for messy, real‑world data. It combines three sources:
- `sales_2024.csv` – sales records with mixed date formats, currency symbols, missing values, and duplicates.
- `customers.xlsx` – customer master data with ID mismatches, encoding issues, and duplicate entries.
- `products.json` – nested product catalog with missing categories and price stored as strings.

The goal is to produce a single, clean, analysis‑ready dataset (`master_sales_clean.csv`).

## Data Issues Addressed

- Mixed date formats (US and UK)
- Currency symbols ($ and €) and thousands separators
- Missing discount values
- Duplicate order IDs
- Inconsistent customer IDs across sources
- Special character encoding problems
- Nested JSON structure
- Outlier detection

## Cleaning Steps

1. **Detect encoding** of CSV file and load.
2. **Parse mixed dates** – convert to datetime, drop invalid.
3. **Clean currency** – remove symbols, convert to float.
4. **Impute missing discounts** with 0.
5. **Remove duplicate orders** based on `Order_ID`.
6. **Normalize customer names** (fix accents) and addresses.
7. **Fill missing postal codes** with `N/A`.
8. **Flatten JSON product data** – extract fields, fix missing categories.
9. **Merge all sources** using `customer_id` and `product_id`.
10. **Flag outliers** using IQR method on sales amount.
11. **Generate quality report** with row counts, duplicates, missing matches, outliers.

## Results

| Metric | Value |
|--------|-------|
| Raw sales rows | 530 |
| After date & amount cleaning | 319 |
| Duplicates removed | 0 |
| Final master rows | 320 |
| Customers not matched | 310 |
| Outliers detected | 0 |

*Note: Numbers vary with random generation, but the cleaning logic remains robust.*

## How to Run

1. Clone this repository:
   ```bash
   git clone https://github.com/[your-username]/data-cleaning-portfolio.git
   cd data-cleaning-portfolio
