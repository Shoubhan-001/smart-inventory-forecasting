import sqlite3
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge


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

    base_errors = []
    ml_errors = []
    evaluated_skus = 0

    for _, group in df.groupby("product_name"):
        values = group["units_sold"].astype(float).to_numpy()
        if len(values) < 4:
            continue

        X_rows, y_rows, base_preds = [], [], []
        running_sum = values[0]
        for i in range(1, len(values)):
            base_pred = running_sum / i
            running_sum += values[i]
            if i >= 3:
                lag1 = values[i - 1]
                lag2 = values[i - 2]
                roll3 = float(np.mean(values[i - 3 : i]))
                X_rows.append([lag1, lag2, roll3])
                y_rows.append(values[i])
                base_preds.append(base_pred)

        if len(X_rows) < 2:
            continue

        X = np.array(X_rows, dtype=float)
        y = np.array(y_rows, dtype=float)
        split = max(1, int(len(X) * 0.7))
        if split >= len(X):
            continue

        model = Ridge(alpha=1.0)
        model.fit(X[:split], y[:split])
        ml_preds = model.predict(X[split:])

        evaluated_skus += 1
        base_errors.extend(y[split:] - np.array(base_preds[split:]))
        ml_errors.extend(y[split:] - ml_preds)

    if not ml_errors:
        print("Not enough rows per SKU for ML split evaluation.")
        return

    b_err = np.array(base_errors, dtype=float)
    m_err = np.array(ml_errors, dtype=float)

    print(f"Evaluated SKUs: {evaluated_skus} | Test Samples: {len(m_err)}")
    print(f"Baseline MAE:  {np.mean(np.abs(b_err)):.2f} | RMSE: {np.sqrt(np.mean(b_err**2)):.2f}")
    print(f"Ridge ML MAE:  {np.mean(np.abs(m_err)):.2f} | RMSE: {np.sqrt(np.mean(m_err**2)):.2f}")


if __name__ == "__main__":
    main()