# Sales Analytics Dashboard

An interactive sales analytics dashboard built with Python, Streamlit, Pandas, and Plotly.

## Features

- KPI cards for total sales, total profit, unique orders, and profit margin
- Filters for order date, region, and category
- Monthly sales trend
- Sales by region
- Profit by category
- Top 10 products by sales
- Filtered records table and CSV download

## Dataset

The repository includes `sales_data.csv`, a small illustrative sample dataset created for this starter project. It is not real company data. Replace it with your own properly licensed dataset when available, keeping the required columns:

`Order Date, Order ID, Region, Category, Product, Sales, Profit, Quantity`

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
```

Install dependencies and start the app:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Sign in at https://share.streamlit.io/ with GitHub.
2. Choose **Create app**.
3. Select this repository: `rebiyamalik/Sales-Analytics-Dashboard`.
4. Select branch `main`.
5. Set the app file path to `app.py`.
6. Deploy.

No secrets or external credentials are required for this sample app.
