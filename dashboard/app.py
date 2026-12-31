
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="E-Commerce Intelligence Dashboard",
    page_icon="🛒",
    layout="wide"
)

# Load dataset
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cleaned_superstore.csv"

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH, parse_dates=["Order Date"])
    return data

try:
    df = load_data()
except Exception as e:
    st.error(f"Dataset loading failed: {e}")
    st.stop()

# Dashboard title
st.title("🛒 E-Commerce Profitability & Customer Intelligence")
st.markdown("### Sales | Profitability | Customer Analytics")
st.divider()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    options=sorted(df["Region"].dropna().unique()),
    default=sorted(df["Region"].dropna().unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].dropna().unique()),
    default=sorted(df["Category"].dropna().unique())
)

filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories))
].copy()

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# KPI calculations
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
total_customers = filtered_df["Customer ID"].nunique()

profit_margin = (
    (total_profit / total_sales) * 100
    if total_sales else 0
)

# KPI cards
st.subheader("📊 Business Performance")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Sales", f"${total_sales:,.2f}")
col2.metric("Total Profit", f"${total_profit:,.2f}")
col3.metric("Total Orders", f"{total_orders:,}")
col4.metric("Customers", f"{total_customers:,}")
col5.metric("Profit Margin", f"{profit_margin:.2f}%")

st.divider()

# Category analysis
st.subheader("📦 Category Performance")

category_data = (
    filtered_df.groupby("Category", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
)

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        category_data,
        x="Category",
        y="Sales",
        color="Category",
        title="Sales by Category"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        category_data,
        x="Category",
        y="Profit",
        color="Category",
        title="Profit by Category"
    )
    st.plotly_chart(fig, use_container_width=True)

# Regional analysis
st.subheader("🌍 Regional Performance")

region_data = (
    filtered_df.groupby("Region", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
)

fig = px.bar(
    region_data,
    x="Region",
    y=["Sales", "Profit"],
    barmode="group",
    title="Sales and Profit by Region"
)
st.plotly_chart(fig, use_container_width=True)

# Monthly sales trend
st.subheader("📈 Monthly Sales Trend")

monthly_data = (
    filtered_df.set_index("Order Date")
    .resample("ME")["Sales"]
    .sum()
    .reset_index()
)

fig = px.line(
    monthly_data,
    x="Order Date",
    y="Sales",
    markers=True,
    title="Monthly Sales Over Time"
)
st.plotly_chart(fig, use_container_width=True)

# Customer segment analysis
st.subheader("👥 Customer Segment Analysis")

segment_data = (
    filtered_df.groupby("Segment", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
)

col1, col2 = st.columns(2)

with col1:
    fig = px.pie(
        segment_data,
        names="Segment",
        values="Sales",
        title="Sales Share by Customer Segment"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        segment_data,
        x="Segment",
        y="Profit",
        color="Segment",
        title="Profit by Customer Segment"
    )
    st.plotly_chart(fig, use_container_width=True)

# Discount analysis
st.subheader("🏷️ Discount vs Profit Analysis")

discount_data = (
    filtered_df.groupby("Discount", as_index=False)
    .agg(Profit=("Profit", "mean"))
)

fig = px.bar(
    discount_data,
    x="Discount",
    y="Profit",
    title="Average Profit at Different Discount Levels"
)
st.plotly_chart(fig, use_container_width=True)

# Top profitable products
st.subheader("🏆 Top 10 Profitable Products")

product_data = (
    filtered_df.groupby("Product Name", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
    .sort_values("Profit", ascending=False)
    .head(10)
)

st.dataframe(product_data, use_container_width=True)

# Customer profitability
st.subheader("💡 Customer Profitability")

customer_data = (
    filtered_df.groupby("Customer Name", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
    .sort_values("Profit", ascending=False)
    .head(10)
)

st.dataframe(customer_data, use_container_width=True)

# Raw data
with st.expander("🔍 View Filtered Dataset"):
    st.dataframe(filtered_df, use_container_width=True)

st.divider()
st.caption("E-Commerce Profitability & Customer Intelligence | Data Analytics Project")
