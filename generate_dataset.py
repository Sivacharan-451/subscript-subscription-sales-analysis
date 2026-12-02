
import pandas as pd
import numpy as np
from pathlib import Path

# -----------------------------------
# 1. Project configuration
# -----------------------------------

np.random.seed(42)

TOTAL_RECORDS = 5000
SNAPSHOT_DATE = pd.Timestamp("2025-12-31")

# Create data folder
Path("data").mkdir(exist_ok=True)

# -----------------------------------
# 2. Generate subscription IDs
# -----------------------------------

subscription_ids = [
    f"SUB{i:05d}" for i in range(1, TOTAL_RECORDS + 1)
]

customer_ids = [
    f"CUST{i:05d}" for i in range(1, 4201)
]

# -----------------------------------
# 3. Generate customer information
# -----------------------------------

customer_id = np.random.choice(
    customer_ids,
    size=TOTAL_RECORDS,
    replace=True
)

regions = [
    "North",
    "South",
    "East",
    "West",
    "Central"
]

region = np.random.choice(
    regions,
    size=TOTAL_RECORDS,
    p=[0.20, 0.30, 0.15, 0.20, 0.15]
)

sales_channels = [
    "Website",
    "Sales Team",
    "Partner"
]

sales_channel = np.random.choice(
    sales_channels,
    size=TOTAL_RECORDS,
    p=[0.55, 0.30, 0.15]
)

# -----------------------------------
# 4. Generate subscription plans
# -----------------------------------

plans = ["Basic", "Standard", "Premium"]

plan = np.random.choice(
    plans,
    size=TOTAL_RECORDS,
    p=[0.45, 0.35, 0.20]
)

plan_prices = {
    "Basic": 499,
    "Standard": 999,
    "Premium": 1999
}

monthly_price = np.array([
    plan_prices[p] for p in plan
])

# -----------------------------------
# 5. Generate billing cycles
# -----------------------------------

billing_cycle = np.random.choice(
    ["Monthly", "Annual"],
    size=TOTAL_RECORDS,
    p=[0.70, 0.30]
)

# Annual subscriptions receive
# a 15% discount.

contract_amount = np.where(
    billing_cycle == "Annual",
    monthly_price * 12 * 0.85,
    monthly_price
)

# -----------------------------------
# 6. Generate subscription start dates
# -----------------------------------

start_dates = pd.to_datetime(
    np.random.randint(
        pd.Timestamp("2023-01-01").value // 10**9,
        SNAPSHOT_DATE.value // 10**9,
        size=TOTAL_RECORDS
    ),
    unit="s"
).normalize()

# -----------------------------------
# 7. Generate subscription durations
# -----------------------------------

duration_months = np.random.randint(
    1,
    25,
    size=TOTAL_RECORDS
)

planned_end_dates = (
    start_dates
    + pd.to_timedelta(
        duration_months * 30,
        unit="D"
    )
)

# -----------------------------------
# 8. Generate subscription status
# -----------------------------------

status = []
end_dates = []

for i in range(TOTAL_RECORDS):

    start_date = start_dates[i]
    planned_end = planned_end_dates[i]

    # Subscription has not ended yet
    if planned_end > SNAPSHOT_DATE:

        # Some customers cancel early
        if np.random.random() < 0.15:

            cancellation_date = (
                start_date
                + pd.to_timedelta(
                    np.random.randint(
                        30,
                        max(
                            31,
                            int(
                                (SNAPSHOT_DATE - start_date)
                                .days
                            )
                        )
                    ),
                    unit="D"
                )
            )

            if cancellation_date <= SNAPSHOT_DATE:

                status.append("Cancelled")
                end_dates.append(cancellation_date)

            else:
                status.append("Active")
                end_dates.append(pd.NaT)

        else:
            status.append("Active")
            end_dates.append(pd.NaT)

    else:
        status.append("Expired")
        end_dates.append(planned_end)

# -----------------------------------
# 9. Generate renewal counts
# -----------------------------------

renewal_count = np.random.randint(
    0,
    13,
    size=TOTAL_RECORDS
)

# -----------------------------------
# 10. Create final dataset
# -----------------------------------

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

# -----------------------------------
# 11. Introduce data quality issues
# -----------------------------------

# Missing monthly prices
missing_price_rows = np.random.choice(
    df.index,
    size=25,
    replace=False
)

df.loc[
    missing_price_rows,
    "Monthly_Price"
] = np.nan

# Missing regions
missing_region_rows = np.random.choice(
    df.index,
    size=20,
    replace=False
)

df.loc[
    missing_region_rows,
    "Region"
] = np.nan

# Inconsistent plan labels
df.loc[
    df.sample(15, random_state=1).index,
    "Plan"
] = "basic"

# Inconsistent sales channel labels
df.loc[
    df.sample(15, random_state=2).index,
    "Sales_Channel"
] = "website"

# Duplicate records
duplicate_rows = df.sample(
    15,
    random_state=3
)

df = pd.concat(
    [df, duplicate_rows],
    ignore_index=True
)

# -----------------------------------
# 12. Save dataset
# -----------------------------------

df.to_csv(
    "data/subscription_sales_raw.csv",
    index=False
)

print("Dataset created successfully!")
print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nFirst 5 records:")
print(df.head())

print("\nDataset information:")
print(df.info())
