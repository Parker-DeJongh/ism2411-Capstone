'''
ISM2411 Capstone - Retail Store Sales Analysis
Author: Parker DeJongh
Date: 12/6/2026

Business Questions:
1.) Which product categories generate the most revenue, and does this differ across the four different regions?
2.) How do the sale revenues change throughout the year, and which months preform above or below the monthly average?
3.) Which product categories have the highest average quantity sold per order?

Ai Disclosure:
'''

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

#--- 1. Load ---

df = pd.read_csv("data/capstone_retail.csv")
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

# Dirty Data Observations
# The dataset has 5,000 rows and 6 columns.
# The columns are: Order Date, Product Category, Region, Unit Price, Quantity Sold, and Customer Segment.
# Order date has 17 missing values.
# Region has 134 missing values.
# Quantity Sold has 107 missing values.
# Unit Price is being stored as a text, needs to be converted to a numeric data type for calculations to work.
# Order Date is being stored as a text, needs to be converted to a datetime data type.
# Quantity Sold ranges from 0 to 9999. This max seems to be an outlier and should get looked at.

# --- 2. CLEAN ---

# Standardize column names to lowercase and replace spaces with
# underscores to make the column names easier to work with.
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Convert order_date to datetime so revenue can be analyzed over time.
# Use mixed formats because the dates are not all written the same way.
df["order_date"] = pd.to_datetime(
    df["order_date"], format="mixed", errors="coerce"
)

# Remove rows with missing or invalid dates because we cannot
# determine when these sales occurred.
print("Missing or invalid dates:", df["order_date"].isna().sum())
df = df.dropna(subset=["order_date"])

# Remove dollar signs and commas from unit_price so the values
# can be converted to numbers and used in calculations.
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False)
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

# Remove missing unit prices because revenue cannot be calculated
# without knowing the price of the product.
df = df.dropna(subset=["unit_price"])

# Remove negative unit prices because they represent potential returns.
# My business questions focus on regular sales rather than returns.
print("Negative prices:", (df["unit_price"] < 0).sum())
df = df[df["unit_price"] >= 0].copy()

# Remove quantities of 9999 because they are far above the typical
# quantity sold and appear to be placeholder values.
# Keeping these values could significantly distort revenue and averages.
print("Quantity outliers:", (df["quantity_sold"] == 9999).sum())
df = df[df["quantity_sold"] != 9999].copy()

# Standardize capitalization and remove extra spaces so the same
# product categories are grouped together.
df["product_category"] = df["product_category"].str.strip().str.title()

# Correct the misspelled product categories identified during inspection.
df["product_category"] = df["product_category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

# Remove duplicate rows to avoid counting identical records more than once.
# Without an order ID, identical legitimate purchases cannot be distinguished.
print("Duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates().copy()

# Fill missing quantities with the median because the median represents
# a typical quantity sold and allows us to keep these records.
print("Missing quantities:", df["quantity_sold"].isna().sum())
median_quantity = df["quantity_sold"].median()
df["quantity_sold"] = df["quantity_sold"].fillna(median_quantity)

# Replace missing regions with Unknown so these sales can still be
# included in overall revenue without assigning them to an incorrect region.
df["region"] = df["region"].fillna("Unknown")

# Keep quantities of zero because they may represent cancelled orders
# and do not contribute to total revenue.

# Check the final shape and missing values after cleaning.
print("Clean shape:", df.shape)

print("Missing values after cleaning:")
print(df.isnull().sum())

print("Product categories after cleaning:")
print(df["product_category"].value_counts())

print("Regions after cleaning:")
print(df["region"].value_counts())

print("Median quantity used:", median_quantity)
