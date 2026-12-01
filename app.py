import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import statsmodels.api as sm

from pathlib import Path

# ==============================
# Page Configuration
# ==============================
st.set_page_config(page_title="Retail BI Dashboard", page_icon="📊", layout="wide")

# ==============================
# Load Dataset
# ==============================
DATA_PATH = Path(__file__).parent / "data" / "Superstore sales dataset.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, encoding="latin1")
    return df


df = load_data()
# ==============================
# Sidebar Filters
# ==============================

st.sidebar.title("🛍️ Retail Analytics")
st.sidebar.caption("Business Intelligence & Performance Analysis")
st.sidebar.divider()

filtered_df = df.copy()

# Region Filter
regions = sorted(df["Region"].dropna().unique())

selected_regions = st.sidebar.multiselect(
    "Select Region", options=regions, default=regions
)

filtered_df = filtered_df[filtered_df["Region"].isin(selected_regions)]

# Category Filter
categories = sorted(df["Category"].dropna().unique())

selected_categories = st.sidebar.multiselect(
    "Select Category", options=categories, default=categories
)

filtered_df = filtered_df[filtered_df["Category"].isin(selected_categories)]

# Segment Filter
segments = sorted(df["Segment"].dropna().unique())

selected_segments = st.sidebar.multiselect(
    "Select Customer Segment", options=segments, default=segments
)

filtered_df = filtered_df[filtered_df["Segment"].isin(selected_segments)]
# ==============================
# KPI Metric Cards
# ==============================

st.subheader("📈 Key Performance Indicators")

# Calculate KPIs using filtered data
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_quantity = filtered_df["Quantity"].sum()
total_records = len(filtered_df)

# Calculate overall dataset values for comparison
overall_sales = df["Sales"].sum()
overall_profit = df["Profit"].sum()
overall_quantity = df["Quantity"].sum()
overall_records = len(df)

# Calculate Profit Margin
if total_sales != 0:
    profit_margin = (total_profit / total_sales) * 100
else:
    profit_margin = 0

# Create 4 Professional KPI Cards
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.metric(
        label="💰 Total Sales",
        value=f"${total_sales:,.2f}",
        delta=(
            f"{(total_sales / overall_sales * 100):.1f}% of total"
            if overall_sales != 0
            else None
        ),
    )

with kpi2:
    st.metric(
        label="💵 Total Profit",
        value=f"${total_profit:,.2f}",
        delta=(
            f"{(total_profit / overall_profit * 100):.1f}% of total"
            if overall_profit != 0
            else None
        ),
    )

with kpi3:
    st.metric(
        label="📦 Total Quantity",
        value=f"{total_quantity:,}",
        delta=(
            f"{(total_quantity / overall_quantity * 100):.1f}% of total"
            if overall_quantity != 0
            else None
        ),
    )

with kpi4:
    st.metric(
        label="📊 Profit Margin",
        value=f"{profit_margin:.2f}%",
        help="Profit as a percentage of total sales",
    )

st.divider()
# ==============================
# Dashboard Header
# ==============================
st.title("📊 Retail Business Intelligence Dashboard")

st.markdown("""
Analyze sales performance, profitability, product categories,
and customer segments using interactive business analytics.
""")
st.caption("📅 Retail Sales Performance | Interactive Executive Report")
st.divider()

st.markdown("""
    ### Executive Overview
    Analyze sales, profit, customer segments, and product performance.
    """)
# Chart 4: Sales Trend Over Time
filtered_df["Order Date"] = pd.to_datetime(filtered_df["Order Date"], errors="coerce")

sales_trend = (
    filtered_df.dropna(subset=["Order Date"])
    .assign(Month=lambda x: x["Order Date"].dt.to_period("M").dt.to_timestamp())
    .groupby("Month", as_index=False)["Sales"]
    .sum()
    .sort_values("Month")
)

fig4 = px.line(
    sales_trend, x="Month", y="Sales", title="Monthly Sales Trend", markers=True
)

fig4.update_layout(
    xaxis_title="Month", yaxis_title="Total Sales", template="plotly_white"
)

st.plotly_chart(fig4, use_container_width=True)

st.divider()
# ==============================
# Interactive Plotly Visualizations
# ==============================

st.header("📊 Interactive Business Analysis")

if filtered_df.empty:
    st.warning("No data available for charts. Please change your filters.")

else:

    # Chart 1: Sales by Category
    sales_category = (
        filtered_df.groupby("Category", as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=False)
    )

    fig1 = px.bar(
        sales_category,
        x="Category",
        y="Sales",
        color="Category",
        title="Sales by Category",
        text_auto=".2s",
    )

    fig1.update_layout(
        xaxis_title="Product Category",
        yaxis_title="Total Sales",
        template="plotly_white",
    )

    st.plotly_chart(fig1, use_container_width=True)

    # Chart 2: Profit by Sub-Category
    profit_subcategory = (
        filtered_df.groupby("Sub-Category", as_index=False)["Profit"]
        .sum()
        .sort_values("Profit", ascending=True)
    )

    fig2 = px.bar(
        profit_subcategory,
        x="Profit",
        y="Sub-Category",
        orientation="h",
        color="Profit",
        title="Profit by Sub-Category",
        color_continuous_scale="RdYlGn",
    )

    fig2.update_layout(
        xaxis_title="Total Profit", yaxis_title="Sub-Category", template="plotly_white"
    )

    st.plotly_chart(fig2, use_container_width=True)

    # Chart 3: Relationship between Sales and Profit
    fig3 = px.scatter(
        filtered_df,
        x="Sales",
        y="Profit",
        color="Category",
        size="Quantity",
        hover_data=["Sub-Category", "Region", "Segment"],
        title="Sales vs Profit Relationship",
    )

    fig3.update_layout(
        xaxis_title="Sales", yaxis_title="Profit", template="plotly_white"
    )

    st.plotly_chart(fig3, use_container_width=True)
# ==============================
# Automated Business Insights
# ==============================

st.header("💡 Automated Business Insights")

if not filtered_df.empty:

    # Category with highest sales
    category_sales = (
        filtered_df.groupby("Category")["Sales"].sum().sort_values(ascending=False)
    )

    best_category = category_sales.index[0]
    best_category_sales = category_sales.iloc[0]

    # Sub-category with highest profit
    subcategory_profit = (
        filtered_df.groupby("Sub-Category")["Profit"].sum().sort_values(ascending=False)
    )

    best_subcategory = subcategory_profit.index[0]
    best_subcategory_profit = subcategory_profit.iloc[0]

    # Sub-category with lowest profit
    worst_subcategory = subcategory_profit.index[-1]
    worst_subcategory_profit = subcategory_profit.iloc[-1]

    st.success(
        f"🏆 Top Sales Category: {best_category} "
        f"generated ${best_category_sales:,.2f} in sales."
    )

    st.info(
        f"💰 Most Profitable Sub-Category: {best_subcategory} "
        f"generated ${best_subcategory_profit:,.2f} profit."
    )

    if worst_subcategory_profit < 0:

        st.warning(
            f"⚠️ Loss Alert: {worst_subcategory} "
            f"has a loss of ${abs(worst_subcategory_profit):,.2f}. "
            f"Review its pricing, discounts, and costs."
        )

    else:

        st.info(
            f"📉 Lowest Profit Sub-Category: {worst_subcategory} "
            f"generated ${worst_subcategory_profit:,.2f} profit."
        )

    st.subheader("🎯 Business Recommendation")

    if worst_subcategory_profit < 0:

        st.write(
            f"Consider reviewing the performance of "
            f"{worst_subcategory} to reduce losses, "
            f"while focusing on the profitable "
            f"{best_subcategory} sub-category."
        )

    else:

        st.write(
            f"Focus on expanding sales in {best_category} "
            f"and improving the performance of "
            f"{worst_subcategory}."
        )

else:

    st.warning("No insights available for the selected filters.")

    # ==============================
# Download Filtered Data
# ==============================


csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV",
    data=csv,
    file_name="filtered_superstore_data.csv",
    mime="text/csv",
)
st.divider()

# ==============================
# Dataset Information
# ==============================
st.subheader("Dataset Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Filtered Records", f"{len(filtered_df):,}")

with col2:
    st.metric("Total Columns", len(df.columns))

with col3:
    st.metric("Dataset Status", "Loaded Successfully")

# ==============================
# Data Preview
# ==============================
st.subheader("Data Preview")

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
else:
    st.dataframe(filtered_df.head(10), use_container_width=True)

# ==============================
# Dataset Columns
# ==============================
with st.expander("View Dataset Columns"):
    st.write(df.columns.tolist())
