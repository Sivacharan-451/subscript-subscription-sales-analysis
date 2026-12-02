
import pandas as pd

df = pd.read_csv(
    "data/subscription_sales_raw.csv"
)

print("Shape:")
print(df.shape)

print("\nFirst 5 records:")
print(df.head())

print("\nColumn names:")
print(df.columns)

print("\nSubscription status:")
print(df["Subscription_Status"].value_counts())

print("\nSubscription plans:")
print(df["Plan"].value_counts())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate records:")
print(df.duplicated().sum())
