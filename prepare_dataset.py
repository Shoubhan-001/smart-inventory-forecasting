import pandas as pd

raw_df = pd.read_csv("data/raw/data.csv")

grouped = (
    raw_df.groupby(["Order Date", "Product Name"], as_index=False)["Order Quantity"]
    .sum()
)

df = pd.DataFrame({
    "date": grouped["Order Date"],
    "product_name": grouped["Product Name"],
    "units_sold": grouped["Order Quantity"],
    "stock_left": 50,
    "lead_time_days": 5,
})

df.to_csv("data/raw/sales.csv", index=False)
print("Saved rows to data/raw/sales.csv:", len(df))