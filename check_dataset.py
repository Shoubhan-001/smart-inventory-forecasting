
import csv

file = "data/raw/sales.csv"

with open(file, "r") as f:
    reader = csv.DictReader(f)

    print("Columns:", reader.fieldnames)

    rows = list(reader)

    print("Total records:", len(rows))

    required = [
        "date",
        "product_name",
        "units_sold",
        "stock_left",
        "lead_time_days"
    ]

    if reader.fieldnames == required:
        print("Column verification: Successful")
    else:
        print("Column verification: Failed")

    print("First record:", rows[0] if rows else "No records")
