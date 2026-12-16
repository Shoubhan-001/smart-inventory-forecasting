import sqlite3
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge


def load_clean_sales(db_path: str = "inventory.db") -> pd.DataFrame:
    conn = sqlite3.connect(db_path)
    try:
        df = pd.read_sql_query("SELECT * FROM sales_clean", conn)
    finally:
        conn.close()
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values(["product_name", "date"]).reset_index(drop=True)


def forecast_products(df: pd.DataFrame, forecast_days: int = 7) -> pd.DataFrame:
    results = []

    for prod, grp in df.groupby("product_name"):
        grp = grp.sort_values("date").reset_index(drop=True)
        n = len(grp)
        current_stock = int(grp["stock_left"].iloc[-1])
        lead_time = int(grp["lead_time_days"].iloc[-1])

        if n >= 7:
            # Time-index + day-of-week features for short-horizon demand forecasting
            t = np.arange(n).reshape(-1, 1)
            dow = pd.get_dummies(grp["date"].dt.dayofweek, prefix="dow", drop_first=False)
            X = np.hstack([t, dow.to_numpy()])
            y = grp["units_sold"].to_numpy(dtype=float)

            model = Ridge(alpha=1.0)
            model.fit(X, y)

            future_dates = pd.date_range(grp["date"].iloc[-1] + pd.Timedelta(days=1), periods=forecast_days, freq="D")
            future_t = np.arange(n, n + forecast_days).reshape(-1, 1)
            future_dow = pd.get_dummies(future_dates.dayofweek, prefix="dow", drop_first=False)
            future_dow = future_dow.reindex(columns=dow.columns, fill_value=0)
            X_future = np.hstack([future_t, future_dow.to_numpy()])

            preds = np.clip(model.predict(X_future), 0, None)
            avg_daily_demand = float(np.mean(preds))
            forecast_next_7d = int(round(float(np.sum(preds))))
        else:
            avg_daily_demand = float(grp["units_sold"].mean())
            forecast_next_7d = int(round(avg_daily_demand * forecast_days))

        # Reorder point = lead-time demand + safety buffer (2 days of demand, minimum 5 units)
        safety_stock = max(5, int(round(avg_daily_demand * 2)))
        reorder_point = int(round(avg_daily_demand * lead_time)) + safety_stock

        if current_stock <= reorder_point:
            status = "Reorder Soon"
            suggested_order_qty = max(0, (reorder_point + forecast_next_7d) - current_stock)
        elif current_stock > reorder_point * 2.5:
            status = "Overstocked"
            suggested_order_qty = 0
        else:
            status = "Healthy"
            suggested_order_qty = 0

        results.append({
            "product_name": prod,
            "current_stock": current_stock,
            "lead_time_days": lead_time,
            "avg_daily_demand": round(avg_daily_demand, 2),
            "forecast_next_7d": forecast_next_7d,
            "reorder_point": reorder_point,
            "suggested_order_qty": suggested_order_qty,
            "stock_status": status,
        })

    return pd.DataFrame(results).sort_values("product_name").reset_index(drop=True)


def save_forecast_to_sqlite(forecast_df: pd.DataFrame, db_path: str = "inventory.db") -> None:
    conn = sqlite3.connect(db_path)
    try:
        forecast_df.to_sql("forecast_summary", conn, if_exists="replace", index=False)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    sales_df = load_clean_sales("inventory.db")
    summary_df = forecast_products(sales_df, forecast_days=7)
    save_forecast_to_sqlite(summary_df, "inventory.db")
    print(summary_df.to_string(index=False))
    print("\nSaved forecast_summary table to inventory.db.")