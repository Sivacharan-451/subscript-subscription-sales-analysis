
import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)

total_records = 5000
snapshot_date = pd.Timestamp("2025-12-31")

Path("data").mkdir(exist_ok=True)

# Generate subscription and customer IDs
subscription_ids = [f"SUB{i:05d}" for i in range(1, total_records + 1)]
customer_ids = [f"CUST{i:05d}" for i in range(1, 4201)]

customer_id = np.random.choice(customer_ids, size=total_records)

# Customer regions and sales channels
regions = ["North", "South", "East", "West", "Central"]

region = np.random.choice(
    regions,
    size=total_records,
    p=[0.20, 0.30, 0.15, 0.20, 0.15]
)

sales_channels = ["Website", "Sales Team", "Partner"]

sales_channel = np.random.choice(
    sales_channels,
    size=total_records,
    p=[0.55, 0.30, 0.15]
)

# Subscription plans and their prices
plans = ["Basic", "Standard", "Premium"]

plan = np.random.choice(
    plans,
    size=total_records,
    p=[0.45, 0.35, 0.20]
)

plan_prices = {
    "Basic": 499,
    "Standard": 999,
    "Premium": 1999
}

monthly_price = np.array([plan_prices[p] for p in plan])

# Generate billing information
billing_cycle = np.random.choice(
    ["Monthly", "Annual"],
    size=total_records,
    p=[0.70, 0.30]
)

contract_amount = np.where(
    billing_cycle == "Annual",
    monthly_price * 12 * 0.85,
    monthly_price
)

# Generate subscription start dates
start_dates = pd.to_datetime(
    np.random.randint(
        pd.Timestamp("2023-01-01").value // 10**9,
        snapshot_date.value // 10**9,
        size=total_records
    ),
    unit="s"
).normalize()

# Calculate planned subscription end dates
duration_months = np.random.randint(1, 25, size=total_records)

planned_end_dates = (
    start_dates + pd.to_timedelta(duration_months * 30, unit="D")
)

# Assign subscription status
status = []
end_dates = []

for i in range(total_records):
    start_date = start_dates[i]
    planned_end = planned_end_dates[i]

    if planned_end <= snapshot_date:
        status.append("Expired")
        end_dates.append(planned_end)

    elif np.random.random() < 0.15:
        days_passed = (snapshot_date - start_date).days

        cancellation_days = np.random.randint(
            30,
            max(31, days_passed)
        )

        cancellation_date = start_date + pd.Timedelta(
            days=cancellation_days
        )

        if cancellation_date <= snapshot_date:
            status.append("Cancelled")
            end_dates.append(cancellation_date)
        else:
            status.append("Active")
            end_dates.append(pd.NaT)

    else:
        status.append("Active")
        end_dates.append(pd.NaT)

# Generate renewal counts
renewal_count = np.random.randint(0, 13, size=total_records)

# Create the subscription dataset
df = pd.DataFrame({
    "Subscription_ID": subscription_ids,
    "Customer_ID": customer_id,
    "Subscription_Start_Date": start_dates,
    "Subscription_End_Date": end_dates,
    "Plan": plan,
    "Billing_Cycle": billing_cycle,
    "Subscription_Status": status,
    "Monthly_Price": monthly_price,
    "Contract_Amount": contract_amount,
    "Region": region,
    "Sales_Channel": sales_channel,
    "Renewal_Count": renewal_count
})

# Introduce missing values
missing_price_rows = np.random.choice(df.index, size=25, replace=False)
df.loc[missing_price_rows, "Monthly_Price"] = np.nan

missing_region_rows = np.random.choice(df.index, size=20, replace=False)
df.loc[missing_region_rows, "Region"] = np.nan

# Introduce inconsistent values
df.loc[df.sample(15, random_state=1).index, "Plan"] = "basic"
df.loc[df.sample(15, random_state=2).index, "Sales_Channel"] = "website"

# Add duplicate records
duplicate_rows = df.sample(15, random_state=3)
df = pd.concat([df, duplicate_rows], ignore_index=True)

# Save the dataset
df.to_csv("data/subscription_sales_raw.csv", index=False)

print("Dataset created successfully!")
print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nFirst 5 records:")
print(df.head())

print("\nDataset information:")
df.info()
