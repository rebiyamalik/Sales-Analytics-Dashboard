# Multan Food & Dessert Analytics

An interactive Streamlit dashboard combining public listings for restaurants and ice-cream businesses in Multan with selected published menu-price snapshots. It also retains a separate, clearly labelled sales analytics demonstration.

## Multan areas covered\n\nThe business directory includes listings in Gulgasht Colony, DHA Multan, Buch Villas and nearby Buch Villas/Bosan Road locations. Newly added DHA listings include TLT - The Lost Tribe, Velanto by RAR, English Tea House, Howdy, Spice Bazaar, Ice Touch, AI-CHA and Rasheed Cold Corner. Newly added Buch Villas listings include Tavolo, Eastern Cuisine, Vicky Biryani (opposite Buch Villas), Cozy Cup (near Buch Villas), Snowy Ice Cream Rolls, Khoya Qulfa Ice Cream and Sista Cafe.\n\n## Dashboard sections

### 1. Multan Business Directory
- 27 public local-business listings, including DHA Multan and Buch Villas: 6 restaurants and 6 ice-cream shops
- Business category and Multan area/address
- Public listing rating and review-count snapshot
- Google Maps lookup links
- Filters by business type and area
- Downloadable filtered directory

### 2. Published Menu Prices
- 12 Melado Multan price tiers for scoops, thick shakes and take-home buckets
- 5 Cool N2 Creamery & Cafe (Mall of Multan) items shown on Foodpanda
- Prices shown in PKR, with item names, price notes and source links

### 3. Sales Analytics Demo
The original `sales_data.csv` and sales charts remain available for learning Streamlit and analytics. This transaction dataset is synthetic and is **not** real sales data from any Multan restaurant or ice-cream business. Do not use its sample sales/profit figures as facts about the listed businesses.

## Data notes and limitations

- Business names, addresses, categories, ratings and review counts are a public Google Maps listing snapshot checked on **30 November 2026**. Ratings and review counts may change and can differ by platform or branch.
- Google Maps lookup links are search links, intended to help verify the current location/listing.
- Menu prices are selected published online prices checked on **30 November 2026**. They are not complete menus and may vary by branch, offer or ordering channel. Confirm prices before purchase.
- No actual revenue, order volume, customer count, or profit data is included for the named businesses because those figures were not published by the sources used.
- The data files preserve source names, URLs and check dates so they can be refreshed later.

## Sources

- Melado official Multan branch and price page: https://melado.com.pk/branches/multan
  - Lists three Multan locations (Gulgasht, Mall of Multan, Model Town) and published scoop, shake and bucket price tiers.
- Cool N2 Creamery & Cafe — Mall of Multan on Foodpanda: https://www.foodpanda.pk/restaurant/x0xw/cool-n2-creamery-and-cafe-mall-of-multan
  - Menu page displays the selected ice cream cup and shake prices included in the snapshot.
- Individual public listing/map search links are included in `multan_food_businesses.csv`.

## Files

- `app.py` — Streamlit application
- `multan_food_businesses.csv` — 12 public local-business listing snapshots
- `menu_price_snapshot.csv` — 17 published menu-price rows in PKR
- `sales_data.csv` — illustrative transaction sample for the separate demo tab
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

## Image handling

Business photos are downloaded and cached server-side by the Streamlit app to reduce broken images caused by browser hotlink restrictions. If a business-specific photo cannot be retrieved, the dashboard uses a labelled representative category image (restaurant, burger, café, or ice cream), not a photo claimed to depict that business. Photo sources are stored in the business CSV.
