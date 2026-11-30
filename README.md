# Multan Food & Dessert Analytics

An interactive Streamlit dashboard combining a directory of publicly listed restaurants and ice-cream businesses in Multan with selected online menu-price snapshots. It also retains a separate, clearly labelled sales analytics demo.

## Dashboard sections

### 1. Multan Business Directory
- Publicly listed restaurants and ice-cream shops
- Business category and Multan area
- Public listing rating and review-count snapshot
- Links to look up each business on Google Maps
- Filters by business type and area
- Downloadable filtered directory

### 2. Published Menu Prices
- Selected Melado Multan menu price tiers
- Selected Cool N2 Creamery & Cafe (Mall of Multan) menu items listed on Foodpanda
- Prices displayed in PKR
- Source links and snapshot date

### 3. Sales Analytics Demo
The original `sales_data.csv` and sales charts remain available for learning Streamlit and analytics. This transaction dataset is synthetic and is **not** real sales data from any Multan restaurant or ice-cream business. Do not use its sample sales/profit figures as facts about the listed businesses.

## Real-world data and limitations

- Business details, areas, addresses, listing ratings, and review counts are a point-in-time public local-business listing snapshot collected on **30 November 2026**.
- Ratings and review counts can change and may differ across platforms or branches. Use the linked listing/map search to verify current details before visiting.
- Menu prices are selected published online prices captured on **30 November 2026**. They are not complete menus and may change by branch, offer, or ordering channel. Confirm with the business or ordering platform before purchase.
- No actual business revenue, order volume, customer count, or profit data is included because those figures are not publicly established by the sources used here.

## Data sources

- **Melado Multan official branch/menu page:** https://melado.com.pk/branches/multan
  - Published Multan prices include scoop/cup/cone tiers, thick shakes, and take-home buckets.
- **Cool N2 Creamery & Cafe — Mall of Multan on Foodpanda:** https://www.foodpanda.pk/restaurant/x0xw/cool-n2-creamery-and-cafe-mall-of-multan
  - Selected ice-cream cup and shake prices shown in the online menu.
- **Multan ice-cream business directory:** https://www.bizsouthasia.com/PK/multan/ice-cream-shop
- **Multan ice-cream and dessert listings:** https://restaurantguru.com/ice-cream-Multan-m13
- Individual business map/search links are included in `multan_food_businesses.csv`.

## Files

- `app.py` — Streamlit application
- `multan_food_businesses.csv` — public local-business listing snapshot
- `menu_price_snapshot.csv` — selected published menu prices in PKR
- `sales_data.csv` — synthetic transaction sample for the separate demo tab
- `requirements.txt` — Python dependencies

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
```

Install dependencies and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Sign in at https://share.streamlit.io/ using GitHub.
2. Select **Create app**.
3. Choose repository `rebiyamalik/Sales-Analytics-Dashboard`.
4. Choose branch `main`.
5. Set the main file path to `app.py`.
6. Deploy.

The app does not require secrets or external credentials.
