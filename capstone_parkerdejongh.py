'''
ISM2411 Capstone - Retail Store Sales Analysis
Author: Parker DeJongh
Date: 12/6/2026

Business Questions:
1.) Which product categories generate the most revenue, and does this differ across the four different regions?
2.) How do the sale revenues change throughout the year, and which months perform above or below the monthly average?
3.) Which product categories have the highest average quantity sold per order?

Ai Disclosure: I used ChatGPT to help me understand why my cleaning codes were not working. It also helped me understand 
how to read the Terminal. It also gave me pointers on how to organize my code better so I would not have so many redundant 
codes. It also helped me understand what each code does so I could make a good description of each part of my work.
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

# This standardizes column names to lowercase and replace spaces with
# underscores to make the column names easier to handle.
df.columns = df.columns.str.lower().str.replace(" ", "_")

# This converts order_date to datetime so revenue is able to be analyzed over time.
# Since the dates are not ordered in all the same way I used the mix format.
df["order_date"] = pd.to_datetime(
    df["order_date"], format="mixed", errors="coerce"
)

# This removes rows with missing or invalid dates because I cannot
# determine when these sales occurred so I do not want to use these sales for the final analysis.
print("Missing or invalid dates:", df["order_date"].isna().sum())
df = df.dropna(subset=["order_date"])

# This removes dollar signs and commas from unit_price so the values
# can be converted to numbers and used in calculations.
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False)
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

# This removes missing unit prices because I cannot calculate revenue
# without knowing the price of the certain product.
df = df.dropna(subset=["unit_price"])

# This removes negative unit prices as they represent returns.
# Since none of my business questions focus on returns I am going to drop these to just keep regular sales.
print("Negative prices:", (df["unit_price"] < 0).sum())
df = df[df["unit_price"] >= 0].copy()

# This removes quantities of 9999 because they are far above the typical
# quantity sold and appear to be a placeholder value.
# Keeping these outliers will make our revenue and averages not accurate.
print("Quantity outliers:", (df["quantity_sold"] == 9999).sum())
df = df[df["quantity_sold"] != 9999].copy()

# This standardizes capitalization and removes extra spaces so the same
# product categories can be grouped together.
df["product_category"] = df["product_category"].str.strip().str.title()

# This corrects the misspelled product categories identified during my inspection.
df["product_category"] = df["product_category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

# This removes duplicate rows to avoid counting identical records more than once.
# Since there are no order IDs, I can not distinguish identical legitimate purchases.
print("Duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates().copy()

# This fills missing quantities with the median because the median represents
# a typical quantity sold and allows me to keep these records and use them towards my final analysis.
print("Missing quantities:", df["quantity_sold"].isna().sum())
median_quantity = df["quantity_sold"].median()
df["quantity_sold"] = df["quantity_sold"].fillna(median_quantity)

# This replaces missing regions with Unknown so I can still use theses sales
# and include them in my overall revenue calculations.
df["region"] = df["region"].fillna("Unknown")

# I am goint to keep the quantities of zero because they may represent cancelled orders
# and do not contribute to the total revenue.

# THis checks the final shape and missing values after I cleaned the data and filled in missing values.
print("Clean shape:", df.shape)

print("Missing values after cleaning:")
print(df.isnull().sum())

print("Product categories after cleaning:")
print(df["product_category"].value_counts())

print("Regions after cleaning:")
print(df["region"].value_counts())

print("Median quantity used:", median_quantity)

# --- 3. DERIVED COLUMNS ---

# This is the calculation for the revenue for each order line by multiplying
# the unit price by the quantity sold.
df["revenue"] = df["unit_price"] * df["quantity_sold"]

# This extracts the month from the order date so I can compare
# the revenue generated throughout the year.
df["month"] = df["order_date"].dt.month

# This extracts the quarter from the order date so I can
# analyze sales by quarter.
df["quarter"] = df["order_date"].dt.quarter

# This checks that the three new columns were created correctly, and lets me see them.
print("Derived columns:")
print(df[["unit_price", "quantity_sold", "revenue", "month", "quarter"]].head())

print("Shape after adding the derived columns:", df.shape)

# --- 4. DESCRIPTIVE SUMMARY ---

# This provides summary statistics for the cleaned dataset
# so I can understand the distribution of the numeric values.
print("Descriptive stats (clean):")
print(df.describe())

# This calculates the total revenue generated by each region
# and sorts the regions from highest to lowest revenue.
print("Revenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))

# --- 5. BUSINESS QUESTION 1 ---

# Which product categories generate the most revenue,
# and does this differ across the four different regions?

# This groups the data by product category and calculates
# the total revenue generated by each category.
category_revenue = df.groupby("product_category")["revenue"].sum()

# This sorts the categories from highest to lowest revenue
# so I can easily compare their performance.
category_revenue = category_revenue.sort_values(ascending=False)

print("Business Question 1:")
print("Total revenue by product category:")
print(category_revenue)

# This excludes the unknown region because I want to 
#know about the four knwon regions.
known_regions = df[df["region"] != "Unknown"]

# This calculates the revenue generated by each product
# category within each of the four regions.
regional_revenue = known_regions.groupby(
    ["product_category", "region"]
)["revenue"].sum().unstack()

print("Product category revenue by region:")
print(regional_revenue)

# This identifies which product category generates
# the most revenue in each of the four regions.
print("Highest revenue product category in each region:")
print(regional_revenue.idxmax())

# This creates a bar graph to visually compare the total
# revenue generated by each product category.
plt.figure(figsize=(12, 6))
plt.bar(category_revenue.index, category_revenue.values, color="#003366")
plt.title("Total Revenue by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Revenue ($)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("charts/revenue_by_category.png", dpi=300)
plt.show()

# Finding:
# The electronics generated the most revenue at $830,518.13 and was
# the highest revenue-generating product category in all of the four regions,
# with the West generating the most electronics revenue at $314,788.56.

# --- 6. BUSINESS QUESTION 2 ---

# How does sales revenue change throughout the year,
# and which months perform above or below the average
# monthly revenue?

# This calculates the total revenue for each month.
monthly_revenue = df.groupby("month")["revenue"].sum().reset_index()

print("Business Question 2:")
print("Monthly Revenue:")
print(monthly_revenue)

# This calculates the average monthly revenue.
average_monthly_revenue = monthly_revenue["revenue"].mean()

print("Average Monthly Revenue:", round(average_monthly_revenue, 2))

# I need to identify the months that performed above average.
above_average = monthly_revenue[
    monthly_revenue["revenue"] > average_monthly_revenue
]

print("Months Above Average:")
print(above_average)

# I need to identify the months that performed below average.
below_average = monthly_revenue[
    monthly_revenue["revenue"] < average_monthly_revenue
]

print("Months Below Average:")
print(below_average)

# This identifies the highest and lowest revenue months.
print("Highest Revenue Month:")
print(monthly_revenue.loc[monthly_revenue["revenue"].idxmax()])

print("Lowest Revenue Month:")
print(monthly_revenue.loc[monthly_revenue["revenue"].idxmin()])

# This creates my line graph showing the monthly revenue.
plt.figure(figsize=(12, 6))

plt.plot(monthly_revenue["month"], monthly_revenue["revenue"],
         marker="o", linewidth=2, color="#003366",
         label="Monthly Revenue")

# I need to add a horizontal line representing the average monthly revenue for comparison.
plt.axhline(average_monthly_revenue, color="red",
            linestyle="--", label="Average Monthly Revenue")

plt.title("Monthly Sales Revenue in 2025")
plt.xlabel("Month")
plt.ylabel("Revenue ($)")

plt.xticks(range(1, 13),
           ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])

plt.legend()
plt.tight_layout()
plt.savefig("charts/monthly_revenue.png", dpi=300)
plt.show()

# Finding:
# The sales revenue generally increased throughout the year,
# with January having the lowest revenue at $123,576.64 and
# December having the highest revenue at $216,243.15.
# June, August, October, November, and December all performed
# above the average monthly revenue of $168,926.53.

# --- 7. BUSINESS QUESTION 3 ---

# Which product categories have the highest average
# quantity sold per order line?

# This calculates the average quantity sold by product category.
average_quantity = df.groupby("product_category")["quantity_sold"].mean().reset_index()

# Sort from highest to lowest average quantity
average_quantity = average_quantity.sort_values("quantity_sold", ascending=False)

print("Business Question 3:")
print("Average Quantity Sold by Product Category:")
print(average_quantity)

# This creates a bar graph comparing average quantities.
plt.figure(figsize=(12, 6))

plt.bar(average_quantity["product_category"],
        average_quantity["quantity_sold"],
        color="#003366")

plt.title("Average Quantity Sold by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Average Quantity Sold per Order Line")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("charts/average_quantity_by_category.png", dpi=300)
plt.show()

# Finding: 
# Office Supplies had the highest average quantity sold
# per order at 8.70 units, while Furniture had the lowest
# at 1.86 units. Although Electronics generated the most revenue,
# it had the second-lowest average quantity sold, which is intersting.

# --- 8. SAVE CLEAN DATA ---

#This saves the cleaned dataset to a new CSV file for future use.
print("Capstone completion:")
df.to_csv("data/clean_data.csv", index=False)
print("Capstone complete. Clean data saved to data/clean_data.csv")
print("Final dataset shape:", df.shape)