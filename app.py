from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

BASE_DIR = Path(__file__).parent
BUSINESSES_PATH = BASE_DIR / "multan_food_businesses.csv"
PRICES_PATH = BASE_DIR / "menu_price_snapshot.csv"
SALES_PATH = BASE_DIR / "sales_data.csv"
SNAPSHOT_DATE = "30 November 2026"

st.set_page_config(
    page_title="Multan Food & Dessert Analytics",
    page_icon="🍦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Design system ----------
st.markdown(
    """
    <style>
    :root {
        --ink: #172b4d;
        --muted: #61738a;
        --teal: #0f766e;
        --teal-soft: #e5f5f2;
        --blue: #3157a4;
        --blue-soft: #edf2ff;
        --rose: #be5572;
        --rose-soft: #fff0f4;
        --canvas: #f5f7fb;
        --line: #e5eaf1;
    }
    html, body, [class*="css"] {
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    [data-testid="stAppViewContainer"] { background: var(--canvas); }
    [data-testid="stHeader"] { background: rgba(245,247,251,.88); }
    [data-testid="stSidebar"] {
        background: #eef2f7;
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }
    .block-container {
        max-width: 1440px;
        padding-top: 1.6rem;
        padding-bottom: 3.2rem;
    }
    #MainMenu, footer { visibility: hidden; }
    .hero {
        position: relative;
        isolation: isolate;
        overflow: hidden;
        min-height: 410px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 3rem 3.2rem;
        border-radius: 24px;
        color: white;
        background-color: #111827;
        background-image:
            linear-gradient(90deg,
                rgba(0, 0, 0, .54) 0%,
                rgba(0, 0, 0, .30) 48%,
                rgba(0, 0, 0, .06) 100%),
            url("https://images.unsplash.com/photo-1696950169706-d4533c32f81a?auto=format&fit=crop&w=2400&q=85");
        background-size: cover;
        background-position: center 52%;
        box-shadow: 0 16px 36px rgba(22, 49, 76, .16);
        margin: .25rem 0 1.25rem 0;
    }
    .hero-kicker {
        display: inline-block;
        padding: .34rem .7rem;
        border: 1px solid rgba(255,255,255,.24);
        border-radius: 999px;
        color: #d9f8f1;
        background: rgba(255,255,255,.10);
        font-size: .72rem;
        font-weight: 700;
        letter-spacing: .11em;
        text-transform: uppercase;
    }
    .hero h1 {
        margin: .85rem 0 .45rem 0;
        color: white;
        font-size: clamp(2rem, 4vw, 3.1rem);
        line-height: 1.08;
        font-weight: 800;
        letter-spacing: -.04em;
    }
    .hero p {
        max-width: 760px;
        margin: 0;
        color: #dbe9ef;
        font-size: 1rem;
        line-height: 1.65;
    }
    .hero-foot {
        margin-top: 1.05rem;
        color: #e1edf3;
        font-size: .78rem;
        font-weight: 650;
        text-shadow: 0 1px 3px rgba(0,0,0,.5);
    }
    .hero-source {
        position: absolute;
        right: 1.15rem;
        bottom: .85rem;
        z-index: 1;
        color: rgba(255,255,255,.78);
        font-size: .63rem;
        text-shadow: 0 1px 3px rgba(0,0,0,.5);
    }
    .hero-source a {
        color: white !important;
        text-decoration: underline;
    }
    .section-heading { margin: .4rem 0 1rem 0; }
    .section-heading .eyebrow {
        color: var(--teal);
        font-size: .70rem;
        font-weight: 800;
        letter-spacing: .12em;
        text-transform: uppercase;
        margin-bottom: .25rem;
    }
    .section-heading h2 {
        margin: 0;
        color: var(--ink);
        font-size: 1.55rem;
        line-height: 1.25;
        font-weight: 780;
        letter-spacing: -.025em;
    }
    .section-heading p {
        margin: .38rem 0 0 0;
        color: var(--muted);
        font-size: .91rem;
    }
    .metric-card {
        height: 126px;
        padding: 1rem 1.1rem;
        border: 1px solid var(--line);
        border-radius: 17px;
        background: white;
        box-shadow: 0 4px 14px rgba(25, 45, 75, .035);
    }
    .metric-top {
        display: flex;
        align-items: center;
        gap: .5rem;
        color: var(--muted);
        font-size: .76rem;
        font-weight: 700;
    }
    .metric-icon {
        display: inline-flex;
        width: 29px;
        height: 29px;
        align-items: center;
        justify-content: center;
        border-radius: 9px;
        background: var(--metric-soft, var(--teal-soft));
        font-size: 1rem;
    }
    .metric-value {
        margin-top: .62rem;
        color: var(--ink);
        font-size: 1.72rem;
        font-weight: 800;
        line-height: 1.1;
        letter-spacing: -.035em;
    }
    .metric-detail {
        margin-top: .25rem;
        color: #8290a3;
        font-size: .69rem;
    }
    .business-card {
        min-height: 390px;
        height: 100%;
        margin-bottom: 1rem;
        padding: 0;
        overflow: hidden;
        border: 1px solid var(--line);
        border-radius: 17px;
        background: white;
        box-shadow: 0 5px 16px rgba(25, 45, 75, .04);
        transition: transform .16s ease, box-shadow .16s ease;
    }
    div[data-testid="stImage"] img {
        width: 100%;
        height: 180px;
        object-fit: cover;
        border-radius: 13px;
        background: #eaf0f4;
        box-shadow: 0 8px 22px rgba(25, 45, 75, .08);
    }
    div[data-testid="stHorizontalBlock"] div[data-testid="stImage"] img {
        border-radius: 20px;
    }
    .business-card-body {
        min-height: 205px;
        margin-top: .25rem;
        padding: 1rem 1.05rem 1.05rem 1.05rem;
        border: 1px solid var(--line);
        border-radius: 0 0 15px 15px;
        background: white;
        box-shadow: 0 5px 16px rgba(25,45,75,.035);
    }
    .photo-credit {
        display: block;
        margin-top: .35rem;
        color: #94a0af !important;
        font-size: .63rem;
        text-decoration: none !important;
    }
    .photo-placeholder {
        display:flex;
        height:180px;
        align-items:center;
        justify-content:center;
        flex-direction:column;
        gap:.4rem;
        border-radius:13px;
        background:linear-gradient(135deg,#e8f4f2,#f2edf6);
        color:#62758b;
        font-size:2.2rem;
    }
    .photo-placeholder span {
        font-size:.68rem;
        font-weight:750;
        letter-spacing:.04em;
        text-transform:uppercase;
    }
    .business-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(25, 45, 75, .08);
    }
    .business-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: .5rem;
        margin-bottom: .75rem;
    }
    .business-type {
        padding: .28rem .55rem;
        border-radius: 999px;
        background: var(--blue-soft);
        color: var(--blue);
        font-size: .65rem;
        font-weight: 800;
        letter-spacing: .04em;
        text-transform: uppercase;
    }
    .business-type.ice {
        background: var(--rose-soft);
        color: var(--rose);
    }
    .business-rating {
        color: #9a6715;
        font-size: .78rem;
        font-weight: 800;
    }
    .business-name {
        min-height: 2.7rem;
        color: var(--ink);
        font-size: 1.02rem;
        line-height: 1.3;
        font-weight: 780;
    }
    .business-category {
        margin-top: .22rem;
        color: var(--muted);
        font-size: .77rem;
    }
    .business-area {
        margin-top: .8rem;
        color: #53667e;
        font-size: .75rem;
    }
    .business-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: .5rem;
        margin-top: .85rem;
        padding-top: .65rem;
        border-top: 1px solid #edf0f4;
        color: #8794a6;
        font-size: .69rem;
    }
    .business-link {
        color: var(--teal) !important;
        font-size: .73rem;
        font-weight: 800;
        text-decoration: none !important;
    }
    .business-link:hover { text-decoration: underline !important; }
    .note-box {
        padding: .85rem 1rem;
        border: 1px solid #d9e8ee;
        border-left: 4px solid var(--teal);
        border-radius: 12px;
        background: #f0f8f8;
        color: #466273;
        font-size: .82rem;
        line-height: 1.5;
        margin: .7rem 0 1rem 0;
    }
    .subtle-label {
        margin: .3rem 0 .55rem 0;
        color: #61738a;
        font-size: .78rem;
        font-weight: 750;
        letter-spacing: .06em;
        text-transform: uppercase;
    }
    div[data-testid="stTabs"] > div[role="tablist"] {
        gap: .45rem;
        padding: .4rem;
        border: 1px solid var(--line);
        border-radius: 14px;
        background: #edf1f6;
    }
    div[data-testid="stTabs"] button[role="tab"] {
        min-height: 2.75rem;
        padding: .55rem 1rem;
        border: 0;
        border-radius: 10px;
        color: #53667e;
        font-weight: 750;
    }
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        color: var(--ink);
        background: white;
        box-shadow: 0 2px 8px rgba(25,45,75,.08);
    }
    div[data-testid="stPlotlyChart"] {
        padding: .35rem;
        border: 1px solid var(--line);
        border-radius: 16px;
        background: white;
        box-shadow: 0 4px 14px rgba(25,45,75,.025);
    }
    div[data-testid="stDataFrame"] {
        overflow: hidden;
        border: 1px solid var(--line);
        border-radius: 14px;
        background: white;
    }
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px;
        font-weight: 700;
    }
    div.stDownloadButton > button {
        border: 1px solid #c9dedb;
        color: #155e59;
        background: #eff9f7;
    }
    div[data-testid="stAlert"] { border-radius: 12px; }
    .footer-line {
        padding-top: .8rem;
        color: #8a97a8;
        font-size: .73rem;
        text-align: center;
    }
    @media (max-width: 700px) {
        .hero {
            min-height: 340px;
            padding: 1.6rem;
            border-radius: 18px;
            background-position: 58% center;
            background-image:
                linear-gradient(90deg,
                    rgba(0, 0, 0, .58) 0%,
                    rgba(0, 0, 0, .34) 68%,
                    rgba(0, 0, 0, .10) 100%),
                url("https://images.unsplash.com/photo-1696950169706-d4533c32f81a?auto=format&fit=crop&w=2400&q=85");
        }
        .hero p { max-width: 95%; font-size: .88rem; }
        .hero-source { right: .8rem; bottom: .7rem; font-size: .56rem; }
        .metric-card { height: 115px; }
        .metric-value { font-size: 1.45rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def section_heading(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="section-heading">
            <div class="eyebrow">{escape(eyebrow)}</div>
            <h2>{escape(title)}</h2>
            <p>{escape(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, detail: str, icon: str, soft_color: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card" style="--metric-soft:{soft_color}">
            <div class="metric-top">
                <span class="metric-icon">{escape(icon)}</span>
                <span>{escape(label)}</span>
            </div>
            <div class="metric-value">{escape(value)}</div>
            <div class="metric-detail">{escape(detail)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_chart(fig, height: int = 340):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color="#53667e", size=11),
        margin=dict(l=10, r=16, t=28, b=12),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            title=None,
            font=dict(size=10),
        ),
        hoverlabel=dict(bgcolor="#172b4d", font_color="white"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#e5eaf1")
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#edf1f5",
        gridwidth=1,
        zeroline=False,
        linecolor="#e5eaf1",
    )
    return fig


@st.cache_data(ttl=86400, show_spinner=False)
def load_remote_image(url: str):
    """Fetch remote photos on the Streamlit server so browser hotlink/CORS limits do not break cards."""
    if not isinstance(url, str) or not url.startswith("https://"):
        return None
    try:
        response = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; MultanFoodAnalytics/1.0)",
                "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
            },
            timeout=(5, 15),
        )
        response.raise_for_status()
        content_type = response.headers.get("content-type", "").lower()
        if not content_type.startswith("image/") or len(response.content) > 8 * 1024 * 1024:
            return None
        return response.content
    except requests.RequestException:
        return None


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

# ---------- Hero ----------
st.markdown(
    f"""
    <div class="hero">
        <span class="hero-kicker">Multan • Food & Dessert Explorer</span>
        <h1>Discover Multan's<br>food scene.</h1>
        <p>Explore local restaurants, find ice-cream spots, compare published menu prices,
        and inspect the data behind every view.</p>
        <div class="hero-foot">PUBLIC LISTING & MENU SNAPSHOT · {SNAPSHOT_DATE.upper()}</div>
        <div class="hero-source">Representative Pakistani food photo · <a href="https://unsplash.com/photos/a-bowl-of-food-with-meat-and-vegetables-on-a-table-5UQQEeZrHyE" target="_blank" rel="noopener noreferrer">Photo source ↗</a></div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="note-box">
        <strong>Data transparency:</strong> Business ratings and review counts are public-listing snapshots,
        and menu prices are selected published prices. Neither represents actual revenue, customer volume,
        or profit for the named businesses.
    </div>
    """,
    unsafe_allow_html=True,
)

directory_tab, price_tab, demo_tab = st.tabs(
    ["📍  Business directory", "🍨  Menu price explorer", "📊  Sales demo"]
)

# ---------- Business directory ----------
with directory_tab:
    section_heading(
        "Explore local businesses",
        "Restaurants & ice-cream spots",
        "Filter by business type, area, or name. Open a listing to check its latest location and details.",
    )

    with st.container():
        filter_col1, filter_col2, filter_col3 = st.columns([1, 1, 1.25])
        types = sorted(businesses["business_type"].dropna().unique().tolist())
        areas = sorted(businesses["area"].dropna().unique().tolist())

        with filter_col1:
            selected_types = st.multiselect("Business type", types, default=types, key="biz_types")
        with filter_col2:
            selected_areas = st.multiselect("Area", areas, default=areas, key="biz_areas")
        with filter_col3:
            search_text = st.text_input("Search business", placeholder="Try: Melado, Gulgasht...", key="biz_search")

    visible = businesses[
        businesses["business_type"].isin(selected_types)
        & businesses["area"].isin(selected_areas)
    ].copy()
    if search_text.strip():
        term = search_text.strip().casefold()
        searchable = visible[["name", "category", "area", "address"]].fillna("").astype(str).agg(" ".join, axis=1)
        visible = visible[searchable.str.casefold().str.contains(term, regex=False)]

    if visible.empty:
        st.warning("No businesses match those filters. Try clearing one or more filters.")
    else:
        restaurant_count = int((visible["business_type"] == "Restaurant").sum())
        ice_cream_count = int((visible["business_type"] == "Ice-cream shop").sum())
        average_rating = visible["listing_rating"].mean()
        total_reviews = int(visible["review_count"].sum())

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            metric_card("Businesses listed", f"{len(visible):,}", "Matching your filters", "📍", "#e5f5f2")
        with k2:
            metric_card("Restaurants", f"{restaurant_count:,}", "Public business listings", "🍽️", "#edf2ff")
        with k3:
            metric_card("Ice-cream shops", f"{ice_cream_count:,}", "Public business listings", "🍦", "#fff0f4")
        with k4:
            metric_card("Average rating", f"{average_rating:.2f}/5" if pd.notna(average_rating) else "N/A", f"{total_reviews:,} listing reviews combined", "★", "#fff6e6")

        st.markdown('<div class="subtle-label">Business snapshots</div>', unsafe_allow_html=True)
        card_cols = st.columns(3)
        card_records = visible.sort_values(["business_type", "listing_rating"], ascending=[True, False]).to_dict("records")
        for index, record in enumerate(card_records):
            name = escape(str(record.get("name", "")))
            business_type = str(record.get("business_type", ""))
            type_class = "ice" if business_type == "Ice-cream shop" else ""
            type_label = escape(business_type)
            rating = record.get("listing_rating")
            rating_text = f"★ {float(rating):.1f}/5" if pd.notna(rating) else "Rating N/A"
            area = escape(str(record.get("area", "")))
            category = escape(str(record.get("category", "")))
            reviews = int(record.get("review_count", 0))
            raw_url = str(record.get("map_url", ""))
            safe_url = escape(raw_url, quote=True) if raw_url.startswith("https://") else "#"
            raw_image = str(record.get("image_url", "")).strip()
            photo_source = str(record.get("image_source_url", "")).strip()
            fallback_image = str(record.get("fallback_image_url", "")).strip()
            fallback_source = str(record.get("fallback_image_source_url", "")).strip()
            photo_loaded = False
            used_fallback = False
            with card_cols[index % 3]:
                image_bytes = load_remote_image(raw_image)
                if image_bytes:
                    try:
                        st.image(image_bytes, use_container_width=True)
                        photo_loaded = True
                    except Exception:
                        photo_loaded = False

                if not photo_loaded:
                    fallback_bytes = load_remote_image(fallback_image)
                    if fallback_bytes:
                        try:
                            st.image(fallback_bytes, use_container_width=True)
                            photo_loaded = True
                            used_fallback = True
                        except Exception:
                            photo_loaded = False

                if not photo_loaded:
                    st.markdown(
                        f'<div class="photo-placeholder">{"🍦" if type_class else "🍽️"}<span>Photo unavailable</span></div>',
                        unsafe_allow_html=True,
                    )

                safe_photo_source = escape(fallback_source if used_fallback else photo_source, quote=True)
                if used_fallback:
                    photo_credit = (
                        f"<a class=\"photo-credit\" href=\"{safe_photo_source}\" target=\"_blank\" rel=\"noopener noreferrer\">Representative image · not this business's own photo ↗</a>"
                        if safe_photo_source else '<span class="photo-credit">Representative category image</span>'
                    )
                elif photo_loaded and photo_source.startswith("https://"):
                    photo_credit = f'<a class="photo-credit" href="{escape(photo_source, quote=True)}" target="_blank" rel="noopener noreferrer">Photo source ↗</a>'
                elif not raw_image and photo_source.startswith("https://"):
                    photo_credit = f'<a class="photo-credit" href="{escape(photo_source, quote=True)}" target="_blank" rel="noopener noreferrer">View public photo gallery ↗</a>'
                else:
                    photo_credit = '<span class="photo-credit">Photo source not verified</span>'

                address = escape(str(record.get("address", "")))
                card_html = f"""
                <div class="business-card-body">
                    <div class="business-top">
                        <span class="business-type {type_class}">{type_label}</span>
                        <span class="business-rating">{rating_text}</span>
                    </div>
                    <div class="business-name">{name}</div>
                    <div class="business-category">{category}</div>
                    <div class="business-area">📍 {area}<br>{address}</div>
                    <div class="business-footer">
                        <span>{reviews:,} public listing reviews</span>
                        <a class="business-link" href="{safe_url}" target="_blank" rel="noopener noreferrer">View listing ↗</a>
                    </div>
                    {photo_credit}
                </div>
                """
                st.markdown(card_html, unsafe_allow_html=True)


        with st.expander("View business data table"):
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
            "⬇  Download filtered business directory",
            data=visible.to_csv(index=False).encode("utf-8"),
            file_name="multan_food_businesses_filtered.csv",
            mime="text/csv",
            key="download_businesses",
        )

    with st.expander("About this data"):
        st.markdown(
            "- Business names, categories, addresses, ratings and review counts are public listing snapshots checked on 30 November 2026.\n"
            "- Ratings and review counts can change and may differ between platforms or branches.\n"
            "- Listing links open a map search so you can verify current details.\n"
            "- No actual revenue, order volume, customer counts, or profit data is included."
        )

# ---------- Menu price explorer ----------
with price_tab:
    section_heading(
        "Compare published prices",
        "Menu price explorer",
        "Browse selected ice-cream and dessert items. All prices are displayed in Pakistani rupees (PKR).",
    )

    vendors = sorted(prices["business_name"].dropna().unique().tolist())
    selected_vendor = st.selectbox("Select a business", vendors, label_visibility="collapsed")
    vendor_prices = prices[prices["business_name"] == selected_vendor].copy()

    menu_hero_images = {
        "Melado - Multan": "https://explorerest.sgp1.digitaloceanspaces.com/restaurant/14795/menu/melado-menu-1jpeg-2.jpeg",
        "Cool N2 Creamery & Cafe - Mall of Multan": "https://images.deliveryhero.io/image/fd-pk/Products/16774397.jpg?width=%25s",
    }
    if selected_vendor in menu_hero_images:
        st.image(
            menu_hero_images[selected_vendor],
            caption=f"Product / menu image for {selected_vendor} — see source record for the menu price snapshot.",
            use_container_width=True,
        )

    groups = sorted(vendor_prices["menu_group"].dropna().unique().tolist())
    selected_groups = st.multiselect("Filter menu category", groups, default=groups, key="price_groups")
    vendor_prices = vendor_prices[vendor_prices["menu_group"].isin(selected_groups)]

    if vendor_prices.empty:
        st.warning("No menu items match the selected category.")
    else:
        p1, p2, p3 = st.columns(3)
        with p1:
            metric_card("Menu items", f"{len(vendor_prices):,}", "Published items in this view", "🍨", "#fff0f4")
        with p2:
            metric_card("Lowest listed price", f"Rs. {vendor_prices['price_pkr'].min():,.0f}", "Among selected items", "↘", "#e5f5f2")
        with p3:
            metric_card("Highest listed price", f"Rs. {vendor_prices['price_pkr'].max():,.0f}", "Among selected items", "↗", "#edf2ff")

        st.markdown('<div class="subtle-label">Price comparison</div>', unsafe_allow_html=True)
        chart_prices = vendor_prices.sort_values("price_pkr", ascending=True)
        fig = px.bar(
            chart_prices,
            x="price_pkr",
            y="item_label",
            color="menu_group",
            orientation="h",
            text="price_pkr",
            color_discrete_sequence=["#0f766e", "#5275b8", "#d97892", "#d6a246"],
            labels={"price_pkr": "Published price (PKR)", "item_label": "Menu item", "menu_group": "Menu category"},
        )
        fig.update_traces(texttemplate="Rs. %{text:,.0f}", textposition="outside", cliponaxis=False)
        fig.update_layout(xaxis_title="Price (PKR)", yaxis_title=None, margin=dict(l=8, r=85, t=25, b=10), height=max(330, len(chart_prices) * 38))
        style_chart(fig, height=max(330, len(chart_prices) * 38))
        st.plotly_chart(fig, use_container_width=True)

        with st.expander("View price records and sources"):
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
            "⬇  Download selected menu prices",
            data=vendor_prices.to_csv(index=False).encode("utf-8"),
            file_name="multan_menu_price_snapshot.csv",
            mime="text/csv",
            key="download_prices",
        )

    st.markdown(
        '<div class="note-box">Reference prices only. The snapshot is not a complete menu and may differ by branch, offer, or ordering channel. Confirm with the business before purchasing.</div>',
        unsafe_allow_html=True,
    )

# ---------- Illustrative sales demo ----------
with demo_tab:
    section_heading(
        "Explore dashboard analytics",
        "Sales analytics demo",
        "A separate sample dashboard to demonstrate how transaction-level reporting works.",
    )
    st.warning(
        "This section uses synthetic sample transactions. It is not actual sales data from any Multan restaurant or ice-cream business."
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
        with s1:
            metric_card("Sample sales", f"${total_sales:,.2f}", "Illustrative USD figures", "↗", "#e5f5f2")
        with s2:
            metric_card("Sample profit", f"${total_profit:,.2f}", "Illustrative USD figures", "▣", "#edf2ff")
        with s3:
            metric_card("Sample orders", f"{total_orders:,}", "Unique sample order IDs", "▤", "#fff6e6")
        with s4:
            metric_card("Sample margin", f"{profit_margin:.1f}%", "Sample profit / sample sales", "％", "#fff0f4")

        monthly = (
            filtered.assign(Month=filtered["Order Date"].dt.to_period("M").dt.to_timestamp())
            .groupby("Month", as_index=False)
            .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        )
        left, right = st.columns(2)
        with left:
            st.markdown('<div class="subtle-label">Monthly sample sales</div>', unsafe_allow_html=True)
            fig = px.line(monthly, x="Month", y="Sales", markers=True, color_discrete_sequence=["#0f766e"])
            fig.update_layout(xaxis_title=None, yaxis_title="Sample sales (USD)")
            style_chart(fig)
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.markdown('<div class="subtle-label">Sample sales by region</div>', unsafe_allow_html=True)
            region_sales = filtered.groupby("Region", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
            fig = px.bar(region_sales, x="Region", y="Sales", color="Region", color_discrete_sequence=["#3157a4", "#0f766e", "#d97892", "#d6a246"])
            fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="Sample sales (USD)")
            style_chart(fig)
            st.plotly_chart(fig, use_container_width=True)

        left, right = st.columns(2)
        with left:
            st.markdown('<div class="subtle-label">Sample profit by category</div>', unsafe_allow_html=True)
            category_profit = filtered.groupby("Category", as_index=False)["Profit"].sum()
            fig = px.bar(category_profit, x="Category", y="Profit", color="Category", color_discrete_sequence=["#0f766e", "#3157a4", "#d6a246"])
            fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="Sample profit (USD)")
            style_chart(fig)
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.markdown('<div class="subtle-label">Top sample products</div>', unsafe_allow_html=True)
            top_products = (
                filtered.groupby("Product", as_index=False)["Sales"].sum()
                .nlargest(10, "Sales").sort_values("Sales")
            )
            fig = px.bar(top_products, x="Sales", y="Product", orientation="h", color_discrete_sequence=["#3157a4"])
            fig.update_layout(xaxis_title="Sample sales (USD)", yaxis_title=None)
            style_chart(fig)
            st.plotly_chart(fig, use_container_width=True)

        with st.expander("View sample transaction records"):
            st.dataframe(
                filtered.sort_values("Order Date", ascending=False),
                use_container_width=True,
                hide_index=True,
            )
        st.download_button(
            "⬇  Download illustrative sample records",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name="illustrative_sales_sample.csv",
            mime="text/csv",
            key="download_sales",
        )

st.markdown(
    f'<div class="footer-line">Built with Streamlit · Multan, Pakistan · Data snapshot: {SNAPSHOT_DATE}</div>',
    unsafe_allow_html=True,
)
