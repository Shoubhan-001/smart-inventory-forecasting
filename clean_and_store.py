from pathlib import Path
import re
import sqlite3
import pandas as pd


def clean_product_name(name: str) -> str:
    s = str(name).strip()
    # Unescape doubled CSV quotes
    s = re.sub(r'"{2,}', '"', s)
    # Strip unbalanced outer quotes while preserving meaningful paired inner quotes
    if s.startswith('"') and not s.endswith('"'):
        s = s[1:]
    elif s.endswith('"') and not s.startswith('"'):
        s = s[:-1]
    elif len(s) >= 2 and s.startswith('"') and s.endswith('"'):
        s = s[1:-1].strip()
    # Normalize accidental repeated spaces
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s


def clean_sales_data(csv_path: str = "data/raw/sales.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path)

    # 1. Standardize all dates to YYYY-MM-DD
    df["date"] = pd.to_datetime(df["date"], format="mixed", errors="coerce")
    df = df.dropna(subset=["date", "product_name"]).copy()
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    # 2. Clean text column and remove unnecessary quotation marks
    df["product_name"] = df["product_name"].map(clean_product_name)
    df = df[df["product_name"] != ""].copy()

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


def save_cleaned_csv(df: pd.DataFrame, output_path: str = "data/processed/sales_clean.csv") -> None:
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_file, index=False)


def save_to_sqlite(df: pd.DataFrame, db_path: str = "inventory.db") -> None:
    conn = sqlite3.connect(db_path)
    try:
        df.to_sql("sales_clean", conn, if_exists="replace", index=False)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    cleaned_df = clean_sales_data()
    save_cleaned_csv(cleaned_df)
    save_to_sqlite(cleaned_df)
    print(f"Cleaned {len(cleaned_df)} rows -> data/processed/sales_clean.csv & inventory.db (sales_clean)")