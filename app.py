from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).parent
BUSINESSES_PATH = BASE_DIR / "multan_food_businesses.csv"
PRICES_PATH = BASE_DIR / "menu_price_snapshot.csv"
SALES_PATH = BASE_DIR / "sales_data.csv"
SNAPSHOT_DATE = "30 Nov 2026"

st.set_page_config(
    page_title="Multan Food & Dessert Analytics",
    page_icon="🍦",
    layout="wide",
)

st.title("🍽️ Multan Food & Dessert Analytics")
st.caption(
    "A local discovery and price dashboard for restaurants and ice-cream businesses in Multan, Pakistan."
)
st.info(
    "Real-world section: public business-listing details and published menu-price snapshots. "
    "These are not sales records. Ratings and prices can change; check the linked source before visiting or ordering."
)


@st.cache_data
def load_businesses(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["listing_rating"] = pd.to_numeric(df["listing_rating"], errors="coerce")
    df["review_count"] = pd.to_numeric(df["review_count"], errors="coerce").fillna(0).astype(int)
    return df


@st.cache_data
def load_prices(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["price_pkr"] = pd.to_numeric(df["price_pkr"], errors="coerce")
    return df


@st.cache_data
def load_sales(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["Order Date"])


try:
    businesses = load_businesses(BUSINESSES_PATH)
    prices = load_prices(PRICES_PATH)
except Exception as exc:
    st.error(f"Could not load the Multan public data files: {exc}")
    st.stop()

directory_tab, price_tab, demo_tab = st.tabs(
    ["📍 Multan Business Directory", "🍨 Published Menu Prices", "📊 Sales Analytics Demo"]
)

with directory_tab:
    st.subheader("Restaurants and ice-cream shops in Multan")
    st.caption(
        f"Public listing snapshot captured {SNAPSHOT_DATE}. Review counts and ratings are point-in-time listing metrics, not customer or sales totals."
    )

    filter_col1, filter_col2 = st.columns(2)
    types = sorted(businesses["business_type"].dropna().unique().tolist())
    areas = sorted(businesses["area"].dropna().unique().tolist())
    with filter_col1:
        selected_types = st.multiselect("Business type", types, default=types, key="biz_types")
    with filter_col2:
        selected_areas = st.multiselect("Area", areas, default=areas, key="biz_areas")

    visible = businesses[
        businesses["business_type"].isin(selected_types)
        & businesses["area"].isin(selected_areas)
    ].copy()

    if visible.empty:
        st.warning("No businesses match the selected filters.")
    else:
        restaurant_count = int((visible["business_type"] == "Restaurant").sum())
        ice_cream_count = int((visible["business_type"] == "Ice-cream shop").sum())
        average_rating = visible["listing_rating"].mean()

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Listed businesses", f"{len(visible):,}")
        k2.metric("Restaurants", f"{restaurant_count:,}")
        k3.metric("Ice-cream shops", f"{ice_cream_count:,}")
        k4.metric("Average listing rating", f"{average_rating:.2f}/5" if pd.notna(average_rating) else "N/A")

        chart_left, chart_right = st.columns(2)
        with chart_left:
            st.markdown("#### Most-reviewed listings")
            top_reviewed = visible.nlargest(10, "review_count").sort_values("review_count")
            fig = px.bar(
                top_reviewed,
                x="review_count",
                y="name",
                color="business_type",
                orientation="h",
                hover_data=["listing_rating", "area"],
                labels={"review_count": "Public listing reviews", "name": "Business", "business_type": "Type"},
            )
            fig.update_layout(yaxis_title=None, legend_title="Business type")
            st.plotly_chart(fig, use_container_width=True)

        with chart_right:
            st.markdown("#### Listing ratings")
            rating_data = visible.sort_values("listing_rating", ascending=True)
            fig = px.bar(
                rating_data,
                x="listing_rating",
                y="name",
                color="business_type",
                orientation="h",
                hover_data=["review_count", "area"],
                range_x=[0, 5],
                labels={"listing_rating": "Listing rating (out of 5)", "name": "Business", "business_type": "Type"},
            )
            fig.update_layout(yaxis_title=None, legend_title="Business type")
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("#### Business records")
        display_columns = [
            "name", "business_type", "category", "area", "address",
            "listing_rating", "review_count", "map_url", "source_name",
        ]
        st.dataframe(
            visible[display_columns].sort_values(["business_type", "name"]),
            use_container_width=True,
            hide_index=True,
            column_config={
                "map_url": st.column_config.LinkColumn("Map / listing", display_text="Open listing"),
                "listing_rating": st.column_config.NumberColumn("Rating / 5", format="%.1f"),
                "review_count": st.column_config.NumberColumn("Listing reviews", format="%d"),
            },
        )
        st.download_button(
            "Download filtered business directory (CSV)",
            data=visible.to_csv(index=False).encode("utf-8"),
            file_name="multan_food_businesses_filtered.csv",
            mime="text/csv",
        )

    with st.expander("Data notes and limitations"):
        st.markdown(
            "- Business names, categories, addresses, ratings and review counts were collected from public local-business listings on 30 November 2026.\n"
            "- Ratings and review counts are snapshots and can change; different platforms or branches may show different figures.\n"
            "- The map/listing link opens a search for the business so you can verify its current details.\n"
            "- No actual business revenue, orders, customer counts, or profit data is included."
        )

with price_tab:
    st.subheader("Published menu-price snapshot")
    st.caption(
        "Selected online menu prices captured 30 November 2026. This is not a complete menu and prices may vary by branch, offer, or ordering channel."
    )

    vendors = sorted(prices["business_name"].dropna().unique().tolist())
    selected_vendor = st.selectbox("Choose business", vendors)
    vendor_prices = prices[prices["business_name"] == selected_vendor].copy()

    p1, p2, p3 = st.columns(3)
    p1.metric("Listed menu items", f"{len(vendor_prices):,}")
    p2.metric("Lowest published price", f"PKR {vendor_prices['price_pkr'].min():,.0f}")
    p3.metric("Highest published price", f"PKR {vendor_prices['price_pkr'].max():,.0f}")

    fig = px.bar(
        vendor_prices.sort_values("price_pkr"),
        x="price_pkr",
        y="item_label",
        color="menu_group",
        orientation="h",
        text="price_pkr",
        labels={"price_pkr": "Published price (PKR)", "item_label": "Menu item", "menu_group": "Menu group"},
    )
    fig.update_traces(texttemplate="Rs. %{text:,.0f}", textposition="outside")
    fig.update_layout(yaxis_title=None, xaxis_title="Price (PKR)", margin=dict(r=70))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Price records")
    st.dataframe(
        vendor_prices[["item_label", "menu_group", "price_pkr", "price_note", "source_name", "source_url", "checked_date"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "price_pkr": st.column_config.NumberColumn("Price (PKR)", format="Rs. %.0f"),
            "source_url": st.column_config.LinkColumn("Source page", display_text="Open source"),
        },
    )
    st.download_button(
        "Download menu-price snapshot (CSV)",
        data=vendor_prices.to_csv(index=False).encode("utf-8"),
        file_name="multan_menu_price_snapshot.csv",
        mime="text/csv",
    )
    st.warning(
        "Use these as reference prices only. Confirm the current price with the business or delivery platform before placing an order."
    )

with demo_tab:
    st.subheader("Illustrative sales analytics")
    st.warning(
        "This tab uses a small synthetic sample dataset included for dashboard demonstration. "
        "It is NOT real sales data from Multan restaurants, ice-cream shops, or any named business."
    )

    try:
        sales = load_sales(SALES_PATH)
    except Exception as exc:
        st.error(f"Could not load the illustrative sales data: {exc}")
        st.stop()

    f1, f2, f3 = st.columns(3)
    date_range = f1.date_input(
        "Order date range",
        value=(sales["Order Date"].min().date(), sales["Order Date"].max().date()),
        min_value=sales["Order Date"].min().date(),
        max_value=sales["Order Date"].max().date(),
        key="sales_date_range",
    )
    sale_regions = sorted(sales["Region"].dropna().unique().tolist())
    selected_regions = f2.multiselect("Region", sale_regions, default=sale_regions, key="sales_regions")
    sale_categories = sorted(sales["Category"].dropna().unique().tolist())
    selected_categories = f3.multiselect("Category", sale_categories, default=sale_categories, key="sales_categories")

    filtered = sales.copy()
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
        filtered = filtered[
            filtered["Order Date"].between(
                pd.Timestamp(start_date),
                pd.Timestamp(end_date) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1),
            )
        ]
    filtered = filtered[
        filtered["Region"].isin(selected_regions)
        & filtered["Category"].isin(selected_categories)
    ]

    if filtered.empty:
        st.info("No sample records match the selected filters.")
    else:
        total_sales = filtered["Sales"].sum()
        total_profit = filtered["Profit"].sum()
        total_orders = filtered["Order ID"].nunique()
        profit_margin = (total_profit / total_sales * 100) if total_sales else 0

        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Sample sales (USD)", f"{total_sales:,.2f}")
        s2.metric("Sample profit (USD)", f"{total_profit:,.2f}")
        s3.metric("Sample orders", f"{total_orders:,}")
        s4.metric("Sample profit margin", f"{profit_margin:.1f}%")

        monthly = (
            filtered.assign(Month=filtered["Order Date"].dt.to_period("M").dt.to_timestamp())
            .groupby("Month", as_index=False)
            .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        )
        left, right = st.columns(2)
        with left:
            st.markdown("#### Monthly sample sales")
            fig = px.line(monthly, x="Month", y="Sales", markers=True)
            fig.update_layout(xaxis_title=None, yaxis_title="Sample sales (USD)")
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.markdown("#### Sample sales by region")
            region_sales = filtered.groupby("Region", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
            fig = px.bar(region_sales, x="Region", y="Sales", color="Region")
            fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="Sample sales (USD)")
            st.plotly_chart(fig, use_container_width=True)

        left, right = st.columns(2)
        with left:
            st.markdown("#### Sample profit by category")
            category_profit = filtered.groupby("Category", as_index=False)["Profit"].sum()
            fig = px.bar(category_profit, x="Category", y="Profit", color="Category")
            fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="Sample profit (USD)")
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.markdown("#### Top sample products")
            top_products = (
                filtered.groupby("Product", as_index=False)["Sales"].sum()
                .nlargest(10, "Sales").sort_values("Sales")
            )
            fig = px.bar(top_products, x="Sales", y="Product", orientation="h")
            fig.update_layout(xaxis_title="Sample sales (USD)", yaxis_title=None)
            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            filtered.sort_values("Order Date", ascending=False),
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download illustrative sample records (CSV)",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name="illustrative_sales_sample.csv",
            mime="text/csv",
        )

st.divider()
st.caption("Project data snapshot: 30 November 2026 • Built with Streamlit, Pandas and Plotly.")
