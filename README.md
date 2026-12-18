# Smart Inventory & Demand Forecasting System

End-to-end Python, SQLite, and Flask inventory forecasting application built with real retail sales data (mapped from Kaggle's *Retail Insights: A Comprehensive Sales Dataset*).

## Features
- **Dataset Mapping (`prepare_dataset.py`)**: Maps raw retail CSVs into the standard pipeline schema (`date`, `product_name`, `units_sold`, `stock_left`, `lead_time_days`).
- **Cleaning & Storage (`clean_and_store.py`)**: Normalizes dates, handles missing/negative values, saves `data/processed/sales_clean.csv`, and stores `sales_clean` in `inventory.db`.
- **Demand Forecasting (`forecast_inventory.py`)**: Generates 7-day demand forecasts, reorder points, suggested order quantities, and stock status (`forecast_summary` in `inventory.db`).
- **Excel Reporting (`export_report.py`)**: Exports `inventory_forecast_report.xlsx`.
- **Flask Dashboard (`app.py`, `templates/index.html`)**: Displays Total Products KPI (257 products), live search filtering, 8 forecast columns, and `/download-report` Excel export.

## Run Locally
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 prepare_dataset.py
python3 clean_and_store.py
python3 forecast_inventory.py
python3 export_report.py
python3 app.py