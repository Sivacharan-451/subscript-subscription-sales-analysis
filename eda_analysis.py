
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Load the cleaned dataset
df = pd.read_csv("data/subscription_sales_cleaned.csv")

# Create reports folder
Path("reports").mkdir(exist_ok=True)

# Convert date columns
df["Subscription_Start_Date"] = pd.to_datetime(
    df["Subscription_Start_Date"]
)

df["Subscription_End_Date"] = pd.to_datetime(
    df["Subscription_End_Date"]
)

print("Dataset loaded successfully!")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\nFirst 5 records:")
print(df.head())

print("\nDataset Information:")
df.info()

print("\nStatistical Summary:")
print(df.describe())

print("\nSubscription Plans:")
print(df["Plan"].value_counts())

print("\nSubscription Status:")
print(df["Subscription_Status"].value_counts())

print("\nBilling Cycles:")
print(df["Billing_Cycle"].value_counts())

print("\nRegions:")
print(df["Region"].value_counts())


# Calculate business KPIs
total_subscriptions = df["Subscription_ID"].nunique()
total_customers = df["Customer_ID"].nunique()

active_subscriptions = df.loc[
    df["Subscription_Status"] == "Active",
    "Subscription_ID"
].nunique()

cancelled_subscriptions = df.loc[
    df["Subscription_Status"] == "Cancelled",
    "Subscription_ID"
].nunique()

expired_subscriptions = df.loc[
    df["Subscription_Status"] == "Expired",
    "Subscription_ID"
].nunique()

total_contract_value = df["Contract_Amount"].sum()
average_contract_value = df["Contract_Amount"].mean()

print("\n--- BUSINESS KPIs ---")

print("Total Subscriptions:", total_subscriptions)
print("Total Customers:", total_customers)
print("Active Subscriptions:", active_subscriptions)
print("Cancelled Subscriptions:", cancelled_subscriptions)
print("Expired Subscriptions:", expired_subscriptions)

print("Total Contract Value: ₹", round(total_contract_value, 2))
print("Average Contract Value: ₹", round(average_contract_value, 2))


# Subscription plan analysis
plan_analysis = df.groupby("Plan").agg(
    Total_Subscriptions=("Subscription_ID", "nunique"),
    Total_Customers=("Customer_ID", "nunique"),
    Contract_Value=("Contract_Amount", "sum"),
    Average_Contract_Value=("Contract_Amount", "mean")
).reset_index()

plan_analysis = plan_analysis.sort_values(
    "Contract_Value",
    ascending=False
)

print("\n--- PLAN ANALYSIS ---")
print(plan_analysis)

plt.figure(figsize=(8, 5))
plt.bar(plan_analysis["Plan"], plan_analysis["Contract_Value"])

plt.title("Contract Value by Subscription Plan")
plt.xlabel("Subscription Plan")
plt.ylabel("Contract Value (₹)")

plt.tight_layout()
plt.savefig("reports/plan_analysis.png")
plt.show()


# Monthly subscription sales analysis
df["Subscription_Month"] = (
    df["Subscription_Start_Date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_sales = df.groupby("Subscription_Month").agg(
    New_Subscriptions=("Subscription_ID", "nunique"),
    New_Customers=("Customer_ID", "nunique"),
    Contract_Value=("Contract_Amount", "sum")
).reset_index()

monthly_sales = monthly_sales.sort_values("Subscription_Month")

print("\n--- MONTHLY SALES ---")
print(monthly_sales)

plt.figure(figsize=(14, 6))
plt.plot(
    monthly_sales["Subscription_Month"],
    monthly_sales["Contract_Value"],
    marker="o"
)

plt.title("Monthly Subscription Contract Value")
plt.xlabel("Month")
plt.ylabel("Contract Value (₹)")
plt.xticks(rotation=90)

plt.tight_layout()
plt.savefig("reports/monthly_sales.png")
plt.show()


# Subscription status analysis
status_analysis = df.groupby("Subscription_Status")[
    "Subscription_ID"
].nunique()

print("\n--- SUBSCRIPTION STATUS ---")
print(status_analysis)

plt.figure(figsize=(7, 5))
plt.bar(status_analysis.index, status_analysis.values)

plt.title("Subscription Status Distribution")
plt.xlabel("Status")
plt.ylabel("Number of Subscriptions")

plt.tight_layout()
plt.savefig("reports/subscription_status.png")
plt.show()

cancellation_percentage = (
    cancelled_subscriptions / total_subscriptions * 100
    if total_subscriptions > 0 else 0
)

print(
    "Cancelled Subscription Percentage:",
    round(cancellation_percentage, 2),
    "%"
)


# Region-wise analysis
region_analysis = df.groupby("Region").agg(
    Total_Subscriptions=("Subscription_ID", "nunique"),
    Total_Customers=("Customer_ID", "nunique"),
    Contract_Value=("Contract_Amount", "sum")
).reset_index()

region_analysis = region_analysis.sort_values(
    "Contract_Value",
    ascending=False
)

print("\n--- REGION ANALYSIS ---")
print(region_analysis)

plt.figure(figsize=(9, 5))
plt.bar(region_analysis["Region"], region_analysis["Contract_Value"])

plt.title("Contract Value by Region")
plt.xlabel("Region")
plt.ylabel("Contract Value (₹)")

plt.tight_layout()
plt.savefig("reports/region_analysis.png")
plt.show()


# Billing cycle analysis
billing_analysis = df.groupby("Billing_Cycle").agg(
    Total_Subscriptions=("Subscription_ID", "nunique"),
    Contract_Value=("Contract_Amount", "sum"),
    Average_Contract_Value=("Contract_Amount", "mean")
).reset_index()

print("\n--- BILLING CYCLE ANALYSIS ---")
print(billing_analysis)

plt.figure(figsize=(7, 5))
plt.bar(
    billing_analysis["Billing_Cycle"],
    billing_analysis["Contract_Value"]
)

plt.title("Contract Value by Billing Cycle")
plt.xlabel("Billing Cycle")
plt.ylabel("Contract Value (₹)")

plt.tight_layout()
plt.savefig("reports/billing_analysis.png")
plt.show()


# Sales channel analysis
channel_analysis = df.groupby("Sales_Channel").agg(
    Total_Subscriptions=("Subscription_ID", "nunique"),
    Total_Customers=("Customer_ID", "nunique"),
    Contract_Value=("Contract_Amount", "sum")
).reset_index()

channel_analysis = channel_analysis.sort_values(
    "Contract_Value",
    ascending=False
)

print("\n--- SALES CHANNEL ANALYSIS ---")
print(channel_analysis)

plt.figure(figsize=(8, 5))
plt.bar(
    channel_analysis["Sales_Channel"],
    channel_analysis["Contract_Value"]
)

plt.title("Contract Value by Sales Channel")
plt.xlabel("Sales Channel")
plt.ylabel("Contract Value (₹)")

plt.tight_layout()
plt.savefig("reports/channel_analysis.png")
plt.show()


# Subscription renewal analysis
renewal_analysis = df.groupby("Plan").agg(
    Total_Subscriptions=("Subscription_ID", "nunique"),
    Total_Renewals=("Renewal_Count", "sum"),
    Average_Renewals=("Renewal_Count", "mean")
).reset_index()

print("\n--- RENEWAL ANALYSIS ---")
print(renewal_analysis)

plt.figure(figsize=(8, 5))
plt.bar(
    renewal_analysis["Plan"],
    renewal_analysis["Total_Renewals"]
)

plt.title("Total Renewals by Subscription Plan")
plt.xlabel("Subscription Plan")
plt.ylabel("Total Renewals")

plt.tight_layout()
plt.savefig("reports/renewal_analysis.png")
plt.show()


# Save analysis results
plan_analysis.to_csv("reports/plan_analysis.csv", index=False)
monthly_sales.to_csv("reports/monthly_sales.csv", index=False)
region_analysis.to_csv("reports/region_analysis.csv", index=False)
billing_analysis.to_csv("reports/billing_analysis.csv", index=False)
channel_analysis.to_csv("reports/channel_analysis.csv", index=False)
renewal_analysis.to_csv("reports/renewal_analysis.csv", index=False)

print("\nAll EDA reports saved successfully!")
