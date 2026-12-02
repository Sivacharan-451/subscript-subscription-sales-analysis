
import pandas as pd
import numpy as np

# Load raw dataset
df = pd.read_csv(
    "data/subscription_sales_raw.csv"
)

print("Dataset loaded successfully!")

print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print(df.head())


# Dataset structure
print("\nDataset Information:")
df.info()

# Statistical summary
print("\nStatistical Summary:")
print(df.describe())

# Column names
print("\nColumn Names:")
print(df.columns.tolist())

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())


# Count duplicates before removal
print(
    "Duplicates before cleaning:",
    df.duplicated().sum()
)

# Remove exact duplicate rows
df = df.drop_duplicates()

print(
    "Duplicates after cleaning:",
    df.duplicated().sum()
)


print(
    "Duplicate Subscription IDs:",
    df["Subscription_ID"].duplicated().sum()
)


print(df.isnull().sum())


plan_prices = {
    "Basic": 499,
    "Standard": 999,
    "Premium": 1999
}

df["Monthly_Price"] = df["Monthly_Price"].fillna(
    df["Plan"].map(plan_prices)
)

print(
    "Missing Monthly_Price:",
    df["Monthly_Price"].isnull().sum()
)


df["Region"] = df["Region"].fillna("Unknown")

print(
    "Missing Region:",
    df["Region"].isnull().sum()
)


# Standardize Plan
df["Plan"] = (
    df["Plan"]
    .str.strip()
    .str.title()
)

# Standardize Billing Cycle
df["Billing_Cycle"] = (
    df["Billing_Cycle"]
    .str.strip()
    .str.title()
)

# Standardize Subscription Status
df["Subscription_Status"] = (
    df["Subscription_Status"]
    .str.strip()
    .str.title()
)

# Standardize Region
df["Region"] = (
    df["Region"]
    .str.strip()
    .str.title()
)

# Standardize Sales Channel
df["Sales_Channel"] = (
    df["Sales_Channel"]
    .str.strip()
    .str.title()
)

print(df["Plan"].value_counts())
print(df["Sales_Channel"].value_counts())



# Convert date columns
df["Subscription_Start_Date"] = pd.to_datetime(
    df["Subscription_Start_Date"],
    errors="coerce"
)

df["Subscription_End_Date"] = pd.to_datetime(
    df["Subscription_End_Date"],
    errors="coerce"
)

# Convert numeric columns
df["Monthly_Price"] = pd.to_numeric(
    df["Monthly_Price"],
    errors="coerce"
)

df["Contract_Amount"] = pd.to_numeric(
    df["Contract_Amount"],
    errors="coerce"
)

df["Renewal_Count"] = pd.to_numeric(
    df["Renewal_Count"],
    errors="coerce"
)

print(df.dtypes)


snapshot_date = pd.Timestamp("2025-12-31")

invalid_start_dates = df[
    df["Subscription_Start_Date"] > snapshot_date
]

print(
    "Invalid start dates:",
    len(invalid_start_dates)
)


invalid_end_dates = df[
    df["Subscription_End_Date"].notna()
    &
    (
        df["Subscription_End_Date"]
        <
        df["Subscription_Start_Date"]
    )
]

print(
    "Invalid end dates:",
    len(invalid_end_dates)
)


print(
    "Invalid prices:",
    (df["Monthly_Price"] <= 0).sum()
)

print(
    "Invalid contract amounts:",
    (df["Contract_Amount"] <= 0).sum()
)


df["Contract_Amount"] = np.where(
    df["Billing_Cycle"] == "Annual",
    df["Monthly_Price"] * 12 * 0.85,
    df["Monthly_Price"]
)

df["Contract_Amount"] = df[
    "Contract_Amount"
].round(2)


# Final duplicate check
df = df.drop_duplicates(
    subset=["Subscription_ID"]
)

# Save cleaned dataset
df.to_csv(
    "data/subscription_sales_cleaned.csv",
    index=False
)

print("\nData cleaning completed!")
print("Final rows:", len(df))
print("Final columns:", len(df.columns))

print("\nRemaining missing values:")
print(df.isnull().sum())

print("\nRemaining duplicates:")
print(df.duplicated().sum())

