import pandas as pd

df = pd.read_csv("data/capstone_retail.csv")
# print(df.shape)
# print(df.head())
# df.info()
# print(df.isnull().sum())
# print(df.describe())

# Dirty Data Observations
# The dataset has 5,000 rows and 6 columns.
# The columns are: Order Date, Product Category, Region, Unit Price, Quantity Sold, and Customer Segment.
# Order date has 17 missing values.
# Region has 134 missing values.
# Quantity Sold has 107 missing values.
# Unit Price is being stored as a text, needs to be converted to a numeric data type for calculations to work.
# Order Date is being stored as a text, needs to be converted to a datetime data type.
# Quantity Sold ranges from 0 to 9999. This max seems to be an outlier and should get looked at.

#This shows me a count of all the different values in the product category column.
print(df["Product Category"].value_counts())

#This gets rid of spaces and make all the capitilization the same. I can group most of the values together and see which ones are mispelled.
df["Product Category"] = df["Product Category"].str.strip().str.title()

# I can see which values are mispelled now.
print(df["Product Category"].value_counts())

# I can replace the mispelled values with the correct ones.
df["Product Category"] = df["Product Category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

# I can see that all the values are now correct.
print(df["Product Category"].value_counts())

# I can see how many values there in this column and can include the ones that are missing.
print(df["Region"].value_counts(dropna=False))

# Need to convert dates into actual dates.
dates_check = pd.to_datetime(df["Order Date"], errors="coerce")

# Find the missing dates.
print("Missing dates in original data:", df["Order Date"].isna().sum())

# Which dates are missing or can not be converted into a date.
print("Missing or invalid dates:", dates_check.isna().sum())

#Find which dates can not be converted and how many of each of those dates there are.
print(df.loc[dates_check.isna() & df["Order Date"].notna(), "Order Date"].value_counts())

dates_mixed_check = pd.to_datetime(
    df["Order Date"],
    format="mixed",
    errors="coerce"
)

print("Missing or invalid dates with mixed formats:", dates_mixed_check.isna().sum())

print(
    df.loc[
        dates_mixed_check.isna() & df["Order Date"].notna(),
        "Order Date"
    ].value_counts()
)

print(df["Unit Price"].head())

print(df["Unit Price"].value_counts().head(15))

print(df["Unit Price"].str.contains(r"[^$0-9,.]", na=False).sum())

unusual_prices = df.loc[
     df["Unit Price"].str.contains(r"[^$0-9,.]", na=False),
 "Unit Price"
]

print(unusual_prices.value_counts())

print(df.loc[df["Quantity Sold"] == 9999, ["Quantity Sold", "Product Category", "Region"]])

print("Zero quantities:", (df["Quantity Sold"] == 0).sum())
print("Negative quantities:", (df["Quantity Sold"] < 0).sum())
print("Missing quantities:", df["Quantity Sold"].isna().sum())

print("Exact duplicate rows:", df.duplicated().sum())

print(df[df.duplicated(keep=False)].head(10))

# Clean Unit Price
# Remove dollar signs and convert prices to numbers for calculations.
df["Unit Price Clean"] = df["Unit Price"].str.replace("$", "", regex=False)
df["Unit Price Clean"] = pd.to_numeric(df["Unit Price Clean"], errors="coerce")

print(df["Unit Price Clean"].head())
print(df["Unit Price Clean"].describe())

print("Negative prices:", (df["Unit Price Clean"] < 0).sum())

print(
    df.loc[df["Unit Price Clean"] < 0, ["Unit Price", "Unit Price Clean"]]
    .head(10)
)

print(
    df.loc[df["Unit Price Clean"] < 0].head(10)
)

# Found 144 negative unit prices.
# They appear across multiple categories and regions; the dataset does not
# clearly identify whether they are returns or errors, so they need review.

print(
    df.loc[df["Unit Price Clean"] < 0, "Product Category"].value_counts()
)

# Found 144 negative unit prices across all product categories.
# Furniture had the most (53), but the dataset does not identify these
# as returns or errors, so their meaning is uncertain.

print(
    df.loc[
        df["Unit Price Clean"].isna() & df["Unit Price"].notna(),
        "Unit Price"
    ].value_counts()
)

# Clean Unit Price
# Remove dollar signs and commas so prices can be converted to numbers.
df["Unit Price Clean"] = df["Unit Price"].str.replace("$", "", regex=False)
df["Unit Price Clean"] = df["Unit Price Clean"].str.replace(",", "", regex=False)
df["Unit Price Clean"] = pd.to_numeric(df["Unit Price Clean"], errors="coerce")

print(df["Unit Price Clean"].describe())
print("Prices still missing:", df["Unit Price Clean"].isna().sum())

print("Negative prices:", (df["Unit Price Clean"] < 0).sum())

# All 5,000 unit prices converted to numbers after removing dollar signs and commas.
# Found 148 negative prices across multiple product categories.
# Their meaning is unclear, so they need review before deciding how to handle them.

print(df["Quantity Sold"].describe())
print("Quantities equal to 9999:", (df["Quantity Sold"] == 9999).sum())
print("Zero quantities:", (df["Quantity Sold"] == 0).sum())
print("Negative quantities:", (df["Quantity Sold"] < 0).sum())
print("Missing quantities:", df["Quantity Sold"].isna().sum())

print(df.loc[df["Quantity Sold"] == 9999])

# Found 3 rows with Quantity Sold = 9999.
# This is far above the typical quantity (median 2), so it appears to be an
# unusual value that needs review before analysis.

print(df.loc[df["Quantity Sold"] == 0])

# Found 24 rows with Quantity Sold = 0.
# Their meaning is unclear; they may be incomplete or cancelled orders,
# so review before deciding whether to include them in sales calculations.

print("Exact duplicate rows:", df.duplicated().sum())
print(df[df.duplicated(keep=False)].head(10))

# Found 40 exact duplicate rows.
# Removed exact duplicates to avoid counting identical records more than once.
# Without an order ID, identical legitimate purchases cannot be distinguished.

df = df.drop_duplicates()

# Check the data after removing duplicates.
print("Rows after removing duplicates:", len(df))

print("Missing values after removing duplicates:")
print(df.isnull().sum())

# Check how missing values overlap.
print("Rows missing both region and quantity:",
      df["Region"].isna().mul(df["Quantity Sold"].isna()).sum())

print("Rows missing quantity but have a region:",
      df.loc[df["Quantity Sold"].isna() & df["Region"].notna()].shape[0])

print("Rows missing region but have a quantity:",
      df.loc[df["Region"].isna() & df["Quantity Sold"].notna()].shape[0])

# Calculate revenue
# Multiply unit price by quantity sold to get total revenue for each row.
df["Revenue"] = df["Unit Price Clean"] * df["Quantity Sold"]

print(df[["Unit Price Clean", "Quantity Sold", "Revenue"]].head())

print("Missing revenue values:", df["Revenue"].isna().sum())

# Look at rows where quantity and revenue are missing
print(df[df["Quantity Sold"].isna()][
    ["Order Date", "Product Category", "Region", "Unit Price Clean", "Quantity Sold", "Revenue"]
].head(10))

# Check which categories and regions have missing quantities
print("Missing quantities by category:")
print(df.loc[df["Quantity Sold"].isna(), "Product Category"].value_counts())

print("Missing quantities by region:")
print(df.loc[df["Quantity Sold"].isna(), "Region"].value_counts())

# Convert Order Date to datetime
df["Order Date"] = pd.to_datetime(
    df["Order Date"],
    format="mixed",
    errors="coerce"
)

print("Missing or invalid dates after conversion:", df["Order Date"].isna().sum())

# Reload the original dates so we can inspect their original text
original_dates = pd.read_csv("data/capstone_retail.csv")

dates_check = pd.to_datetime(
    original_dates["Order Date"],
    format="mixed",
    errors="coerce"
)

print("Original blank dates:", original_dates["Order Date"].isna().sum())
print("Nonblank dates that could not be converted:")
print(
    original_dates.loc[
        dates_check.isna() & original_dates["Order Date"].notna(),
        "Order Date"
    ].value_counts()
)

print("Missing regions:", df["Region"].isna().sum())

print("Missing customer segments:", df["Customer Segment"].isna().sum())

# Final missing-value check after cleaning
print("Missing values in each column:")
print(df.isna().sum())
