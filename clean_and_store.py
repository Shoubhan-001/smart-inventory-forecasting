import sqlite3
import pandas as pd


def clean_sales_data(csv_path: str = "data/sales.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path)

    # 1. Standardize all dates to YYYY-MM-DD
    df["date"] = pd.to_datetime(df["date"], format="mixed", errors="coerce")
    df = df.dropna(subset=["date", "product_name"]).copy()
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    # 2. Clean text column
    df["product_name"] = df["product_name"].astype(str).str.strip()

    # 3. Convert numeric columns and handle missing/invalid values
    df["units_sold"] = pd.to_numeric(df["units_sold"], errors="coerce")
    df["stock_left"] = pd.to_numeric(df["stock_left"], errors="coerce")
    df["lead_time_days"] = pd.to_numeric(df["lead_time_days"], errors="coerce")

    # Fill missing units_sold with product median (rounded integer), default 0 if needed
    medians = df.groupby("product_name")["units_sold"].transform("median")
    df["units_sold"] = df["units_sold"].fillna(medians).fillna(0).clip(lower=0).round().astype(int)

    # Fix negative or missing stock_left to 0
    df["stock_left"] = df["stock_left"].fillna(0).clip(lower=0).round().astype(int)

    # Ensure lead_time_days is a positive integer (default 5 if missing/invalid)
    df["lead_time_days"] = df["lead_time_days"].fillna(5).clip(lower=1).round().astype(int)

    # 4. Sort cleanly by product and date
    df = df.sort_values(["product_name", "date"]).reset_index(drop=True)
    return df


def save_to_sqlite(df: pd.DataFrame, db_path: str = "inventory.db") -> None:
    conn = sqlite3.connect(db_path)
    try:
        df.to_sql("sales_clean", conn, if_exists="replace", index=False)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    cleaned_df = clean_sales_data("data/sales.csv")
    save_to_sqlite(cleaned_df, "inventory.db")
    print(f"Cleaned {len(cleaned_df)} rows and saved to inventory.db (table: sales_clean).")