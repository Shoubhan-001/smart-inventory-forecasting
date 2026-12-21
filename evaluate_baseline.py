import sqlite3
import numpy as np
import pandas as pd


def main(db_path: str = "inventory.db"):
    conn = sqlite3.connect(db_path)
    try:
        df = pd.read_sql_query(
            "SELECT date, product_name, units_sold FROM sales_clean",
            conn,
        )
    finally:
        conn.close()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "product_name", "units_sold"]).sort_values(
        ["product_name", "date"]
    )

    errors = []
    evaluated_skus = 0

    for _, group in df.groupby("product_name"):
        values = group["units_sold"].astype(float).tolist()
        if len(values) < 2:
            continue
        evaluated_skus += 1
        running_sum = values[0]
        for i in range(1, len(values)):
            pred = running_sum / i
            errors.append(values[i] - pred)
            running_sum += values[i]

    if not errors:
        print("Not enough multi-date history per SKU for walk-forward backtest.")
        return

    err = np.array(errors, dtype=float)
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    print(f"Evaluated SKUs: {evaluated_skus} | Samples: {len(err)}")
    print(f"Baseline MAE:  {mae:.2f}")
    print(f"Baseline RMSE: {rmse:.2f}")


if __name__ == "__main__":
    main()