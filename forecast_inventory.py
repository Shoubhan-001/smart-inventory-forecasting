import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd


def load_clean_sales(db_path="inventory.db"):
    uri = Path(db_path).resolve().as_uri() + "?mode=ro"

    with closing(sqlite3.connect(uri, uri=True)) as conn:
        df = pd.read_sql_query("SELECT * FROM sales_clean", conn)

    df["date"] = pd.to_datetime(df["date"])

    return df.sort_values(
        ["product_name", "date"]
    ).reset_index(drop=True)


def forecast_products(df, forecast_days=7):
    results = []

    for product, group in df.groupby("product_name"):

        group = group.sort_values("date", kind="stable")

        latest = group.iloc[-1]

        stock = int(latest["stock_left"])
        lead_time = int(latest["lead_time_days"])

        # Historical average baseline
        # Also works for products with only one record
        demand = float(group["units_sold"].mean())

        # Forecast for the next 7 days
        # Assumes one sales record represents one day
        forecast = round(demand * forecast_days)

        # Calculate safety stock
        safety_stock = max(5, round(demand * 2))

        # Calculate reorder point
        reorder_point = round(demand * lead_time) + safety_stock

        # Stock alert system
        order_qty = 0

        if stock <= reorder_point:
            status = "Reorder Soon"

            order_qty = max(
                0,
                reorder_point + forecast - stock
            )

        elif stock > 2.5 * reorder_point:
            status = "Overstocked"

        else:
            status = "Healthy"

        results.append({
            "product_name": product,
            "current_stock": stock,
            "lead_time_days": lead_time,
            "avg_daily_demand": round(demand, 2),
            "forecast_next_7d": forecast,
            "reorder_point": reorder_point,
            "suggested_order_qty": order_qty,
            "stock_status": status,
        })

    return pd.DataFrame(results)


def save_forecast_to_sqlite(
    forecast_df,
    db_path="inventory.db"
):
    with closing(sqlite3.connect(db_path)) as conn:

        forecast_df.to_sql(
            "forecast_summary",
            conn,
            if_exists="replace",
            index=False
        )


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--preview",
        action="store_true",
        help="Check without saving"
    )

    args = parser.parse_args()

    sales = load_clean_sales()

    summary = forecast_products(sales)

    # Check product history
    counts = sales.groupby("product_name").size()

    dates = sales.drop_duplicates(
        ["product_name", "date"]
    )

    gaps = dates.groupby("product_name")["date"].diff().dt.days

    print("Sales rows:", len(sales))

    print("Total products:", len(counts))

    print("Products with 1 record:", (counts == 1).sum())

    print(
        "Products with 2-6 records:",
        counts.between(2, 6).sum()
    )

    print(
        "Products with 7+ records:",
        (counts >= 7).sum()
    )

    print("Average gap in days:", round(gaps.mean(), 2))

    print("Gaps longer than 1 day:", (gaps > 1).sum())

    print(
        "Duplicate product-date rows:",
        len(sales) - len(dates)
    )

    print("Forecast rows:", len(summary))

    print(summary["stock_status"].value_counts().to_string())

    # Verify product coverage
    if (
        not summary["product_name"].is_unique
        or set(summary["product_name"]) != set(counts.index)
    ):
        raise ValueError(
            "Product coverage check failed. Nothing saved."
        )

    # Preview or save results
    if args.preview:
        print("Preview complete. Database unchanged.")

    else:
        save_forecast_to_sqlite(summary)

        print("Saved forecast_summary to inventory.db.")