"""
ChurnGuard Analytics
Customer Churn & Retention Dashboard for Apex Retail
Author: Kwandiwe Sqangwe
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="ChurnGuard Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 ChurnGuard Analytics")
st.subheader("Customer Churn & Retention Dashboard – Apex Retail")

# === Load Data ===
@st.cache_data
def load_data():
    script_dir = Path(__file__).parent
    data_path = script_dir / "data" / "apex_customers.csv"
    df = pd.read_csv(data_path)
    df["join_date"] = pd.to_datetime(df["join_date"])
    df["last_purchase_date"] = pd.to_datetime(df["last_purchase_date"])
    return df

df = load_data()

# === Sidebar Filters ===
st.sidebar.header("🔍 Filters")

provinces = st.sidebar.multiselect(
    "Select Province(s)",
    options=df["province"].unique(),
    default=df["province"].unique()
)

contract_types = st.sidebar.multiselect(
    "Contract Type",
    options=df["contract_type"].unique(),
    default=df["contract_type"].unique()
)

segments = st.sidebar.multiselect(
    "Customer Segment",
    options=df["customer_segment"].unique(),
    default=df["customer_segment"].unique()
)

# Apply filters
filtered_df = df[
    (df["province"].isin(provinces)) &
    (df["contract_type"].isin(contract_types)) &
    (df["customer_segment"].isin(segments))
]

# === KPI Cards ===
st.markdown("### Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Customers", f"{len(filtered_df):,}")

with col2:
    churn_rate = (filtered_df["churn"] == "Yes").mean() * 100
    st.metric("Churn Rate", f"{churn_rate:.1f}%")

with col3:
    avg_spend = filtered_df["monthly_spend"].mean()
    st.metric("Avg Monthly Spend", f"R{avg_spend:,.0f}")

with col4:
    total_revenue_at_risk = filtered_df[filtered_df["churn"] == "Yes"]["total_spend"].sum()
    st.metric("Revenue at Risk (Churned)", f"R{total_revenue_at_risk:,.0f}")

st.divider()

# === Chart ===
st.markdown("### Churn Rate by Province")

churn_by_province = (
    filtered_df.groupby("province")["churn"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .reset_index(name="Churn Rate %")
    .sort_values("Churn Rate %", ascending=False)
)

fig = px.bar(
    churn_by_province,
    x="province",
    y="Churn Rate %",
    color="Churn Rate %",
    color_continuous_scale="Reds",
    title="Churn Rate by Province"
)
fig.update_layout(xaxis_title="Province", yaxis_title="Churn Rate (%)")

st.plotly_chart(fig, width='stretch')

# === Data Preview ===
st.markdown("### Filtered Data Sample")
st.dataframe(filtered_df.head(20), width='stretch')

st.caption("Data generated for portfolio demonstration purposes | Kwandiwe Sqangwe")
