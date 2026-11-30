from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "sales_data.csv"


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Order Date"])
    required = {
        "Order Date", "Order ID", "Region", "Category",
        "Product", "Sales", "Profit", "Quantity",
    }
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    return df


st.title("📊 Sales Analytics Dashboard")
st.caption("Explore sales performance, profitability, products, and regional trends.")

try:
    data = load_data(DATA_PATH)
except Exception as exc:
    st.error(f"Could not load the sales dataset: {exc}")
    st.stop()

st.sidebar.header("Dashboard Filters")
min_date = data["Order Date"].min().date()
max_date = data["Order Date"].max().date()
date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

regions = sorted(data["Region"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)
categories = sorted(data["Category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect("Category", categories, default=categories)

filtered = data.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        filtered["Order Date"].between(
            pd.Timestamp(start_date), pd.Timestamp(end_date) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
        )
    ]
if selected_regions:
    filtered = filtered[filtered["Region"].isin(selected_regions)]
else:
    filtered = filtered.iloc[0:0]
if selected_categories:
    filtered = filtered[filtered["Category"].isin(selected_categories)]
else:
    filtered = filtered.iloc[0:0]

if filtered.empty:
    st.warning("No records match these filters. Select a wider date range or more categories/regions.")
    st.stop()

total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
total_orders = filtered["Order ID"].nunique()
total_quantity = filtered["Quantity"].sum()
profit_margin = (total_profit / total_sales * 100) if total_sales else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Sales", f"${total_sales:,.2f}")
col2.metric("Total Profit", f"${total_profit:,.2f}")
col3.metric("Orders", f"{total_orders:,}")
col4.metric("Profit Margin", f"{profit_margin:.1f}%")

st.divider()

monthly = (
    filtered.assign(Month=filtered["Order Date"].dt.to_period("M").dt.to_timestamp())
    .groupby("Month", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
)
left, right = st.columns(2)
with left:
    st.subheader("Monthly Sales Trend")
    fig = px.line(monthly, x="Month", y="Sales", markers=True, title="Sales by month")
    fig.update_layout(xaxis_title=None, yaxis_title="Sales ($)")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Sales by Region")
    region_sales = filtered.groupby("Region", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
    fig = px.bar(region_sales, x="Region", y="Sales", color="Region", title="Regional sales")
    fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="Sales ($)")
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Profit by Category")
    category_profit = filtered.groupby("Category", as_index=False)["Profit"].sum()
    fig = px.bar(category_profit, x="Category", y="Profit", color="Category", title="Category profitability")
    fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="Profit ($)")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Top 10 Products by Sales")
    top_products = (
        filtered.groupby("Product", as_index=False)["Sales"].sum()
        .nlargest(10, "Sales").sort_values("Sales")
    )
    fig = px.bar(top_products, x="Sales", y="Product", orientation="h", title="Top products")
    fig.update_layout(xaxis_title="Sales ($)", yaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Filtered Sales Records")
st.caption(f"{len(filtered):,} rows • {total_quantity:,} units sold")
st.dataframe(
    filtered.sort_values("Order Date", ascending=False),
    use_container_width=True,
    hide_index=True,
)

csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data (CSV)",
    data=csv,
    file_name="filtered_sales_data.csv",
    mime="text/csv",
)
