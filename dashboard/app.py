
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Subscription Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background: var(--secondary-background-color);
        padding: 15px;
        border-radius: 10px;
        border: 1px solid rgba(128,128,128,0.15);
    }

    [data-testid="stMetricLabel"] {
        font-size: 14px;
    }

    h1, h2, h3 {
        letter-spacing: -0.5px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 3. FIND PROJECT DATASET
# ============================================================

FILE_NAME = "subscription_sales_cleaned.csv"

SCRIPT_DIR = Path(__file__).resolve().parent

possible_locations = []

# Search the project directory and its parent directories

for folder in [SCRIPT_DIR, *SCRIPT_DIR.parents, Path.cwd()]:

    possible_locations.append(
        folder / "data" / FILE_NAME
    )

    possible_locations.append(
        folder / "Subscription_Sales_Analysis" / "data" / FILE_NAME
    )

# Remove duplicate paths

possible_locations = list(dict.fromkeys(possible_locations))

DATA_PATH = next(
    (path for path in possible_locations if path.is_file()),
    None
)


if DATA_PATH is None:

    st.error("Cleaned dataset not found!")

    st.write("Expected dataset location:")

    st.code(
        str(SCRIPT_DIR.parent / "data" / FILE_NAME)
    )

    st.write("CSV files searched:")

    for path in possible_locations:
        st.write(str(path))

    st.info(
        "Keep the data folder inside Subscription_Sales_Analysis "
        "and place subscription_sales_cleaned.csv inside it."
    )

    st.stop()


# ============================================================
# 4. LOAD DATASET
# ============================================================

@st.cache_data(show_spinner="Loading subscription data...")
def load_data(path):

    data = pd.read_csv(path)

    required_columns = [
        "Subscription_ID",
        "Customer_ID",
        "Subscription_Start_Date",
        "Subscription_End_Date",
        "Plan",
        "Billing_Cycle",
        "Subscription_Status",
        "Monthly_Price",
        "Contract_Amount",
        "Region",
        "Sales_Channel",
        "Renewal_Count"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Convert dates

    data["Subscription_Start_Date"] = pd.to_datetime(
        data["Subscription_Start_Date"],
        errors="coerce"
    )

    data["Subscription_End_Date"] = pd.to_datetime(
        data["Subscription_End_Date"],
        errors="coerce"
    )

    # Convert numeric columns

    numeric_columns = [
        "Monthly_Price",
        "Contract_Amount",
        "Renewal_Count"
    ]

    for col in numeric_columns:

        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        )

    # Standardize text columns

    text_columns = [
        "Plan",
        "Billing_Cycle",
        "Subscription_Status",
        "Region",
        "Sales_Channel"
    ]

    for col in text_columns:

        data[col] = data[col].fillna("Unknown").astype(str).str.strip()

    return data


try:

    df = load_data(str(DATA_PATH))

except Exception as error:

    st.error(f"Unable to load dataset: {error}")
    st.stop()


if df.empty:

    st.warning("Dataset contains no records.")
    st.stop()


if df["Subscription_Start_Date"].notna().sum() == 0:

    st.error("No valid subscription start dates found.")
    st.stop()


# ============================================================
# 5. HELPER FUNCTIONS
# ============================================================

def money(value):

    if pd.isna(value):
        value = 0

    return f"₹{value:,.2f}"


def count_unique(data, column):

    return data[column].nunique()


def format_chart(fig, height=400):

    fig.update_layout(
        height=height,
        margin=dict(
            l=15,
            r=15,
            t=60,
            b=15
        ),
        legend_title_text="",
        title_font_size=17
    )

    return fig


def get_options(column):

    return sorted(
        df[column].dropna().unique().tolist()
    )


# ============================================================
# 6. DASHBOARD HEADER
# ============================================================

st.title("📊 Subscription Sales Analytics")

st.caption(
    "Interactive Business Intelligence Dashboard"
)

st.caption(
    "Analyze subscription performance, customer patterns "
    "and business growth."
)

st.divider()


# ============================================================
# 7. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("Dashboard Filters")

st.sidebar.caption(
    "Apply filters to explore the dataset."
)


# Date filter

valid_dates = df["Subscription_Start_Date"].dropna()

min_date = valid_dates.min().date()
max_date = valid_dates.max().date()

date_range = st.sidebar.date_input(
    "Subscription Start Date",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)):

    if len(date_range) == 2:
        start_date, end_date = date_range

    elif len(date_range) == 1:
        start_date = end_date = date_range[0]

    else:
        start_date, end_date = min_date, max_date

else:

    start_date = end_date = date_range


# Subscription plan

selected_plans = st.sidebar.multiselect(
    "Subscription Plan",
    options=get_options("Plan"),
    default=get_options("Plan")
)


# Region

selected_regions = st.sidebar.multiselect(
    "Region",
    options=get_options("Region"),
    default=get_options("Region")
)


# Subscription status

selected_status = st.sidebar.multiselect(
    "Subscription Status",
    options=get_options("Subscription_Status"),
    default=get_options("Subscription_Status")
)


# Sales channel

selected_channels = st.sidebar.multiselect(
    "Sales Channel",
    options=get_options("Sales_Channel"),
    default=get_options("Sales_Channel")
)


# Billing cycle

selected_billing = st.sidebar.multiselect(
    "Billing Cycle",
    options=get_options("Billing_Cycle"),
    default=get_options("Billing_Cycle")
)


# ============================================================
# 8. APPLY FILTERS
# ============================================================

filtered = df.loc[
    df["Subscription_Start_Date"].dt.date.between(
        start_date,
        end_date
    )
    &
    df["Plan"].isin(selected_plans)
    &
    df["Region"].isin(selected_regions)
    &
    df["Subscription_Status"].isin(selected_status)
    &
    df["Sales_Channel"].isin(selected_channels)
    &
    df["Billing_Cycle"].isin(selected_billing)
].copy()


st.sidebar.divider()

st.sidebar.write(
    f"Showing {len(filtered):,} of {len(df):,} records"
)

if st.sidebar.button(
    "Reset Filters",
    use_container_width=True
):

    st.rerun()


if filtered.empty:

    st.warning(
        "No records found for the selected filters."
    )

    st.stop()


# ============================================================
# 9. CALCULATE BUSINESS KPIs
# ============================================================

total_subscriptions = count_unique(
    filtered,
    "Subscription_ID"
)

total_customers = count_unique(
    filtered,
    "Customer_ID"
)

active_subscriptions = count_unique(
    filtered.loc[
        filtered["Subscription_Status"].str.casefold() == "active"
    ],
    "Subscription_ID"
)

cancelled_subscriptions = count_unique(
    filtered.loc[
        filtered["Subscription_Status"].str.casefold() == "cancelled"
    ],
    "Subscription_ID"
)

total_contract_value = filtered[
    "Contract_Amount"
].sum()

average_contract_value = filtered[
    "Contract_Amount"
].mean()


# ============================================================
# 10. KPI CARDS
# ============================================================

st.subheader("Business Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Subscriptions",
    f"{total_subscriptions:,}"
)

col2.metric(
    "Total Customers",
    f"{total_customers:,}"
)

col3.metric(
    "Active Subscriptions",
    f"{active_subscriptions:,}"
)

col4.metric(
    "Contract Value",
    money(total_contract_value)
)

col5.metric(
    "Average Contract",
    money(average_contract_value)
)

st.caption(
    "Contract value is not the same as recognized revenue "
    "or cash collected."
)

st.divider()


# ============================================================
# 11. DASHBOARD NAVIGATION
# ============================================================

page = st.radio(
    "Select Dashboard Section",

    [
        "Overview",
        "Sales Trends",
        "Subscription Plans",
        "Customer Insights",
        "Regional Performance",
        "Sales Channels",
        "Subscription Status",
        "Data Explorer"
    ],

    horizontal=True,
    label_visibility="collapsed"
)

st.divider()


# ============================================================
# 12. OVERVIEW DASHBOARD
# ============================================================

if page == "Overview":

    st.header("Business Performance Overview")

    col1, col2 = st.columns(2)

    # Subscription status distribution

    status_data = (
        filtered.groupby("Subscription_Status")
        .agg(
            Subscriptions=("Subscription_ID", "nunique")
        )
        .reset_index()
    )

    fig1 = px.pie(
        status_data,
        names="Subscription_Status",
        values="Subscriptions",
        hole=0.5,
        title="Subscription Status Distribution"
    )

    col1.plotly_chart(
        format_chart(fig1),
        use_container_width=True
    )

    # Plan distribution

    plan_data = (
        filtered.groupby("Plan")
        .agg(
            Contract_Value=("Contract_Amount", "sum")
        )
        .reset_index()
    )

    fig2 = px.bar(
        plan_data,
        x="Plan",
        y="Contract_Value",
        color="Plan",
        title="Contract Value by Plan"
    )

    col2.plotly_chart(
        format_chart(fig2),
        use_container_width=True
    )

    # Monthly trend

    monthly = filtered.copy()

    monthly["Month"] = (
        monthly["Subscription_Start_Date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_data = (
        monthly.groupby("Month")
        .agg(
            Subscriptions=("Subscription_ID", "nunique"),
            Contract_Value=("Contract_Amount", "sum")
        )
        .reset_index()
        .sort_values("Month")
    )

    fig3 = px.line(
        monthly_data,
        x="Month",
        y="Contract_Value",
        markers=True,
        title="Monthly Contract Value Trend"
    )

    st.plotly_chart(
        format_chart(fig3, 450),
        use_container_width=True
    )

    st.subheader("Quick Business Summary")

    summary = pd.DataFrame({
        "Metric": [
            "Total Subscriptions",
            "Active Subscriptions",
            "Cancelled Subscriptions",
            "Total Customers",
            "Total Contract Value"
        ],

        "Value": [
            total_subscriptions,
            active_subscriptions,
            cancelled_subscriptions,
            total_customers,
            money(total_contract_value)
        ]
    })

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 13. SALES TRENDS
# ============================================================

elif page == "Sales Trends":

    st.header("Sales Trends Analysis")

    sales = filtered.copy()

    sales["Month"] = (
        sales["Subscription_Start_Date"]
        .dt.to_period("M")
        .astype(str)
    )

    sales["Year"] = (
        sales["Subscription_Start_Date"].dt.year
    )

    monthly_data = (
        sales.groupby("Month")
        .agg(
            New_Subscriptions=("Subscription_ID", "nunique"),
            New_Customers=("Customer_ID", "nunique"),
            Contract_Value=("Contract_Amount", "sum")
        )
        .reset_index()
        .sort_values("Month")
    )

    col1, col2 = st.columns(2)

    # Monthly subscriptions

    fig1 = px.line(
        monthly_data,
        x="Month",
        y="New_Subscriptions",
        markers=True,
        title="Monthly New Subscriptions"
    )

    col1.plotly_chart(
        format_chart(fig1),
        use_container_width=True
    )

    # Monthly contract value

    fig2 = px.line(
        monthly_data,
        x="Month",
        y="Contract_Value",
        markers=True,
        title="Monthly Contract Value"
    )

    col2.plotly_chart(
        format_chart(fig2),
        use_container_width=True
    )

    # Yearly analysis

    yearly_data = (
        sales.groupby("Year")
        .agg(
            Subscriptions=("Subscription_ID", "nunique"),
            Customers=("Customer_ID", "nunique"),
            Contract_Value=("Contract_Amount", "sum")
        )
        .reset_index()
    )

    st.subheader("Yearly Performance")

    st.dataframe(
        yearly_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Monthly Performance")

    st.dataframe(
        monthly_data,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 14. SUBSCRIPTION PLAN ANALYSIS
# ============================================================

elif page == "Subscription Plans":

    st.header("Subscription Plan Analysis")

    plan_data = (
        filtered.groupby("Plan")
        .agg(
            Subscriptions=("Subscription_ID", "nunique"),
            Customers=("Customer_ID", "nunique"),
            Contract_Value=("Contract_Amount", "sum"),
            Average_Contract=("Contract_Amount", "mean")
        )
        .reset_index()
        .sort_values(
            "Contract_Value",
            ascending=False
        )
    )

    billing_data = (
        filtered.groupby("Billing_Cycle")
        .agg(
            Subscriptions=("Subscription_ID", "nunique"),
            Contract_Value=("Contract_Amount", "sum")
        )
        .reset_index()
    )

    col1, col2 = st.columns(2)

    fig1 = px.bar(
        plan_data,
        x="Plan",
        y="Subscriptions",
        color="Plan",
        title="Subscriptions by Plan"
    )

    col1.plotly_chart(
        format_chart(fig1),
        use_container_width=True
    )

    fig2 = px.pie(
        billing_data,
        names="Billing_Cycle",
        values="Contract_Value",
        hole=0.5,
        title="Contract Value by Billing Cycle"
    )

    col2.plotly_chart(
        format_chart(fig2),
        use_container_width=True
    )

    st.subheader("Plan Performance Table")

    st.dataframe(
        plan_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Billing Cycle Performance")

    st.dataframe(
        billing_data,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 15. CUSTOMER INSIGHTS
# ============================================================

elif page == "Customer Insights":

    st.header("Customer Insights")

    customer_data = (
        filtered.groupby("Customer_ID")
        .agg(
            Subscription_Count=("Subscription_ID", "nunique"),
            Total_Contract_Value=("Contract_Amount", "sum"),
            Average_Monthly_Price=("Monthly_Price", "mean")
        )
        .reset_index()
    )

    customer_data["Customer_Type"] = (
        customer_data["Subscription_Count"]
        .apply(
            lambda x:
            "Repeat Customer" if x > 1
            else "Single Subscription Customer"
        )
    )

    repeat_customers = len(
        customer_data[
            customer_data["Customer_Type"] == "Repeat Customer"
        ]
    )

    single_customers = len(
        customer_data[
            customer_data["Customer_Type"]
            == "Single Subscription Customer"
        ]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Customers",
        f"{len(customer_data):,}"
    )

    col2.metric(
        "Repeat Customers",
        f"{repeat_customers:,}"
    )

    col3.metric(
        "Single Subscription Customers",
        f"{single_customers:,}"
    )

    col1, col2 = st.columns(2)

    type_data = (
        customer_data.groupby("Customer_Type")
        .size()
        .reset_index(name="Customers")
    )

    fig1 = px.pie(
        type_data,
        names="Customer_Type",
        values="Customers",
        hole=0.5,
        title="Customer Segmentation"
    )

    col1.plotly_chart(
        format_chart(fig1),
        use_container_width=True
    )

    fig2 = px.histogram(
        customer_data,
        x="Subscription_Count",
        title="Subscriptions per Customer"
    )

    col2.plotly_chart(
        format_chart(fig2),
        use_container_width=True
    )

    st.subheader("Top Customers by Contract Value")

    top_customers = customer_data.sort_values(
        "Total_Contract_Value",
        ascending=False
    ).head(20)

    st.dataframe(
        top_customers,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Customer types are based on the number of subscription "
        "records within the current filtered selection."
    )


# ============================================================
# 16. REGIONAL PERFORMANCE
# ============================================================

elif page == "Regional Performance":

    st.header("Regional Performance Analysis")

    region_data = (
        filtered.groupby("Region")
        .agg(
            Subscriptions=("Subscription_ID", "nunique"),
            Customers=("Customer_ID", "nunique"),
            Contract_Value=("Contract_Amount", "sum")
        )
        .reset_index()
        .sort_values(
            "Contract_Value",
            ascending=False
        )
    )

    col1, col2 = st.columns(2)

    fig1 = px.bar(
        region_data,
        x="Region",
        y="Contract_Value",
        color="Region",
        title="Contract Value by Region"
    )

    col1.plotly_chart(
        format_chart(fig1),
        use_container_width=True
    )

    fig2 = px.bar(
        region_data,
        x="Region",
        y="Subscriptions",
        color="Region",
        title="Subscriptions by Region"
    )

    col2.plotly_chart(
        format_chart(fig2),
        use_container_width=True
    )

    st.subheader("Regional Performance Table")

    st.dataframe(
        region_data,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 17. SALES CHANNEL ANALYSIS
# ============================================================

elif page == "Sales Channels":

    st.header("Sales Channel Analysis")

    channel_data = (
        filtered.groupby("Sales_Channel")
        .agg(
            Subscriptions=("Subscription_ID", "nunique"),
            Customers=("Customer_ID", "nunique"),
            Contract_Value=("Contract_Amount", "sum"),
            Average_Contract=("Contract_Amount", "mean")
        )
        .reset_index()
        .sort_values(
            "Contract_Value",
            ascending=False
        )
    )

    col1, col2 = st.columns(2)

    fig1 = px.bar(
        channel_data,
        x="Sales_Channel",
        y="Subscriptions",
        color="Sales_Channel",
        title="Subscriptions by Sales Channel"
    )

    col1.plotly_chart(
        format_chart(fig1),
        use_container_width=True
    )

    fig2 = px.pie(
        channel_data,
        names="Sales_Channel",
        values="Contract_Value",
        hole=0.5,
        title="Contract Value by Sales Channel"
    )

    col2.plotly_chart(
        format_chart(fig2),
        use_container_width=True
    )

    st.subheader("Channel Performance Table")

    st.dataframe(
        channel_data,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 18. SUBSCRIPTION STATUS ANALYSIS
# ============================================================

elif page == "Subscription Status":

    st.header("Subscription Status Analysis")

    status_data = (
        filtered.groupby("Subscription_Status")
        .agg(
            Subscriptions=("Subscription_ID", "nunique"),
            Customers=("Customer_ID", "nunique"),
            Contract_Value=("Contract_Amount", "sum")
        )
        .reset_index()
    )

    col1, col2 = st.columns(2)

    fig1 = px.bar(
        status_data,
        x="Subscription_Status",
        y="Subscriptions",
        color="Subscription_Status",
        title="Subscriptions by Status"
    )

    col1.plotly_chart(
        format_chart(fig1),
        use_container_width=True
    )

    fig2 = px.bar(
        status_data,
        x="Subscription_Status",
        y="Contract_Value",
        color="Subscription_Status",
        title="Contract Value by Status"
    )

    col2.plotly_chart(
        format_chart(fig2),
        use_container_width=True
    )

    st.subheader("Status Performance Table")

    st.dataframe(
        status_data,
        use_container_width=True,
        hide_index=True
    )

    cancelled_share = (
        cancelled_subscriptions / total_subscriptions * 100
        if total_subscriptions > 0
        else 0
    )

    st.info(
        f"Cancelled subscription share: {cancelled_share:.2f}%. "
        "This is a simple record share, not a time-based churn rate."
    )


# ============================================================
# 19. DATA EXPLORER
# ============================================================

elif page == "Data Explorer":

    st.header("Subscription Data Explorer")

    st.write(
        "Search, explore and download subscription records."
    )

    search = st.text_input(
        "Search by Customer ID or Subscription ID",
        placeholder="Example: CUST00861"
    )

    display_data = filtered.copy()

    if search.strip():

        search = search.strip()

        matching_records = (
            display_data["Customer_ID"]
            .astype(str)
            .str.contains(search, case=False, na=False)
            |
            display_data["Subscription_ID"]
            .astype(str)
            .str.contains(search, case=False, na=False)
        )

        display_data = display_data[
            matching_records
        ]

    st.metric(
        "Matching Records",
        f"{len(display_data):,}"
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

    csv_data = display_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Data",
        data=csv_data,
        file_name="subscription_sales_filtered.csv",
        mime="text/csv"
    )


# ============================================================
# 20. DATA DEFINITIONS AND LIMITATIONS
# ============================================================

with st.expander("Metric Definitions and Data Limitations"):

    st.markdown(
        """
        **Total Contract Value**

        Sum of Contract_Amount for selected subscription records.
        It does not represent recognized revenue or cash collected.

        **Average Contract Value**

        Average Contract_Amount across selected subscription records.

        **Cancelled Subscription Share**

        Cancelled subscriptions divided by all selected subscriptions.
        This is not a time-based or cohort-based churn rate.

        **Customer Segmentation**

        Customers are grouped based on the number of subscription
        records in the current filtered dataset.

        **Renewal Count**

        The original SQL documentation identifies Renewal_Count
        as randomly generated practice data. It should not be
        interpreted as verified customer renewal behaviour.

        **Dataset**

        The supplied dataset is synthetic and is intended for
        learning and portfolio demonstration.
        """
    )


# ============================================================
# 21. FOOTER
# ============================================================

st.divider()

st.caption(
    "Subscription Sales Analysis | "
    "Python · Pandas · SQL · Streamlit · Plotly"
)
