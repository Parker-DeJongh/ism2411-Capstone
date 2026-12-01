import pandas as pd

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

print(df["Product Category"].value_counts())

df["Product Category"] = df["Product Category"].str.strip().str.title()

print(df["Product Category"].value_counts())

df["Product Category"] = df["Product Category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

print(df["Product Category"].value_counts())

print(df["Region"].value_counts(dropna=False))

dates_check = pd.to_datetime(df["Order Date"], errors="coerce")

print("Missing dates in original data:", df["Order Date"].isna().sum())

print("Missing or invalid dates:", dates_check.isna().sum())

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
