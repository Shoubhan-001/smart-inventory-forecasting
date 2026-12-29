# Smart Inventory Management & Demand Forecasting System

## Project Overview

StockSmart is an end-to-end inventory analytics and demand forecasting system that transforms historical retail sales data into actionable inventory insights.

The system integrates data preprocessing, SQLite storage, demand forecasting, inventory optimization, Excel reporting and an interactive Flask dashboard to support inventory planning and replenishment decisions.

## Dashboard Preview

### Inventory Overview

![Inventory Overview](docs/images/dashboard.jpg)

### Inventory Forecast and Product Search

![Inventory Forecast](docs/images/inventory.jpg)

## Key Features

- Historical sales data processing and normalization.
- Automated 7-day demand forecasting.
- Safety stock and reorder point calculations.
- Suggested replenishment quantities.
- Inventory status classification.
- Interactive dashboard with dynamic KPI cards.
- Chart.js inventory distribution visualization.
- Live product search and result counter.
- downloadable Excel inventory reports.
- Responsive desktop, tablet and mobile layouts.
- Read-only database access and backend error handling.
- Baseline and machine learning model comparison.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Database | SQLite |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Visualization | Chart.js |
| Reporting | OpenPyXL, Excel |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Raw Retail Sales Dataset] --> B[Dataset Preparation]
    B --> C[Data Cleaning and Normalization]
    C --> D[(SQLite Sales Database)]
    C --> E[Cleaned Sales CSV]
    D --> F[Demand Forecasting Engine]
    D --> G[Baseline and Ridge Evaluation]
    F --> H[Inventory and Reorder Calculations]
    H --> I[(Forecast Summary)]
    I --> J[Flask Backend]
    I --> K[Excel Report Generation]
    K --> J
    J --> L[StockSmart Dashboard]
    G --> M[MAE and RMSE Results]
```

## Dataset

The project uses retail sales data mapped from Kaggle's *Retail Insights: A Comprehensive Sales Dataset*.

The dataset is transformed into the following schema:

| Column | Description |
|---|---|
| date | Sales date |
| product_name | Product identifier by name |
| units_sold | Quantity sold |
| stock_left | Assumed available inventory |
| lead_time_days | Assumed supplier delivery time |

### Dataset Statistics

| Metric | Value |
|---|---:|
| Processed sales records | 4,252 |
| Unique products | 257 |
| Duplicate product-date records | 0 |
| Products with one record | 113 |
| Products with 2–6 records | 19 |
| Products with 7+ records | 125 |

For this prototype, initial stock is set to 50 units and lead time is set to 5 days for each product.

## Forecasting Methodology

The active forecasting engine uses a historical-average baseline to estimate demand for each product.

### Average Demand

Average Demand = Total Units Sold / Number of Product Sales Records

### Seven-Day Forecast

7-Day Forecast = round(Average Demand × 7)

### Safety Stock

Safety Stock = max(5, round(Average Demand × 2))

### Reorder Point

Reorder Point = round(Average Demand × Lead Time) + Safety Stock

### Suggested Order Quantity

For products requiring replenishment:

Suggested Order Quantity = max(0, Reorder Point + 7-Day Forecast - Current Stock)

For other products, the suggested order quantity is zero.

### Inventory Classification

| Status | Condition |
|---|---|
| Reorder Soon | Current Stock ≤ Reorder Point |
| Overstocked | Current Stock > 2.5 × Reorder Point |
| Healthy | Neither of the above conditions applies |

## Forecast Evaluation

Two forecasting approaches were evaluated using Mean Absolute Error (MAE) and Root Mean Squared Error (RMSE).

### Baseline Backtest

| Metric | Result |
|---|---:|
| Evaluated products | 144 |
| Evaluation samples | 3,995 |
| MAE | 17.12 |
| RMSE | 25.53 |

### Baseline vs Ridge Regression

Evaluated on the same split-test dataset containing 131 products and 1,171 test samples.

| Model | MAE | RMSE |
|---|---:|---:|
| Baseline | 16.66 | 24.42 |
| Ridge Regression | 19.61 | 29.99 |

The baseline remains the active forecasting model because it achieved lower MAE and RMSE values than Ridge Regression on the shared evaluation split.

## Inventory Results

| Inventory Status | Products |
|---|---:|
| Total Products | 257 |
| Healthy | 10 |
| Reorder Soon | 244 |
| Overstocked | 3 |

These results reflect the dataset and the inventory assumptions used in the prototype.

## Project Structure

```text
smart-inventory-forecasting/
├── data/
│   ├── raw/
│   │   ├── data.csv
│   │   └── sales.csv
│   └── processed/
│       └── sales_clean.csv
├── docs/
│   └── images/
│       ├── dashboard.jpg
│       └── inventory.jpg
├── static/
│   └── css/
│       └── style.css
├── templates/
│   └── index.html
├── app.py
├── prepare_dataset.py
├── check_dataset.py
├── clean_and_store.py
├── forecast_inventory.py
├── evaluate_baseline.py
├── evaluate_ml.py
├── export_report.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

Tested using Python 3.14.7.

### Clone the Repository

```bash
git clone https://github.com/Shoubhan-001/smart-inventory-forecasting.git
cd smart-inventory-forecasting
```

### Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Run the Data Pipeline

```bash
python prepare_dataset.py
python check_dataset.py
python clean_and_store.py
python forecast_inventory.py
python export_report.py
```

### Launch the Dashboard

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

An internet connection is required to load Chart.js from its CDN.

### Run Model Evaluation

```bash
python evaluate_baseline.py
python evaluate_ml.py
```

### Preview Forecasts Without Updating the Database

```bash
python forecast_inventory.py --preview
```

## Testing and Validation

- Fresh virtual environment installation verified.
- Complete data pipeline execution verified.
- Tested on Linux and macOS (Apple M2).
- CSV, SQLite and Excel data consistency verified.
- No nulls, negative values or SKU mismatches detected in the audited forecast data.
- Dashboard search and responsive layouts verified.
- Normal Flask routes return HTTP 200.
- Missing database and forecast table return HTTP 503.
- Missing Excel report returns HTTP 404.
- Downloaded Excel report matches the generated report.

## Project Limitations

- Stock levels and supplier lead times are simulated rather than obtained from a live inventory system.
- The forecasting engine assumes that each sales record represents one day. Missing calendar dates are not zero-filled, which may affect demand estimates.
- Historical sales data is sparse, with an average gap of 46.41 days and 3,838 gaps longer than one day.
- Sparse product histories may limit machine learning performance.
- The displayed average demand is rounded to two decimal places, which can cause a small difference when manually recalculating forecast values.
- The application is a local decision-support prototype rather than a production inventory management platform.

## Future Enhancements

- Real-time inventory and sales integration.
- Calendar-aware time-series forecasting.
- Product-level safety stock optimization.
- Automated low-stock notifications.
- User authentication and role-based access.
- Cloud deployment.

## Team Contributions

| Responsibility | Contribution |
|---|---|
| Dashboard and Application Development | Flask integration, frontend implementation, dashboard analytics, backend error handling and end-to-end testing |
| Data and Forecasting Development | Data preprocessing, SQLite pipeline, forecasting algorithms, ML evaluation, inventory validation and Excel reporting |

Developed collaboratively through Git feature branches, code reviews and Pull Requests.
