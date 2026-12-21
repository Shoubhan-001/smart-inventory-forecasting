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
## Forecasting, Data Health & ML Evaluation (Days 6–8)

- **Forecasting pipeline (`forecast_inventory.py`):** Uses read-only SQLite loading (`?mode=ro` with `closing()`), supports `--preview` without mutating the database, and keeps the baseline/moving-average forecast active with a fallback for single-row SKUs.
- **Data health (`4,252` sales rows, `257` products, `0` duplicate product-date rows):**
  - `113` products with 1 record
  - `19` products with 2–6 records
  - `125` products with 7+ records
  - Average gap between records: `46.41` days (`3,838` gaps longer than 1 day)
- **Stock status summary (`forecast_summary`, `257` rows):** `244` Reorder Soon, `10` Healthy, `3` Overstocked.
- **Day 6 baseline backtest (`evaluate_baseline.py`):** `144` SKUs (`3,995` samples) → MAE `17.12`, RMSE `25.53`.
- **Day 7 ML comparison (`evaluate_ml.py`, `scikit-learn` Ridge):** `131` SKUs (`1,171` test samples) → Baseline MAE `16.66` / RMSE `24.42` vs. Ridge ML MAE `19.61` / RMSE `29.99`. Ridge did not beat the baseline on short/noisy SKU histories, so the baseline remains active.
```[cite: 1, 5, 6, 7]

After pasting and saving `README.md`, run these commands in the terminal:

```bash
git status
git add forecast_inventory.py README.md
git commit -m "Day 8: read-only forecast loader, CLI preview, and ML notes"
git push origin feature/ml-forecast
```[cite: 7]