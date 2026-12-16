import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def export_forecast_excel(db_path: str = "inventory.db", output_path: str = "inventory_forecast_report.xlsx") -> str:
    conn = sqlite3.connect(db_path)
    try:
        forecast_df = pd.read_sql_query("SELECT * FROM forecast_summary", conn)
        sales_df = pd.read_sql_query("SELECT * FROM sales_clean", conn)
    finally:
        conn.close()

    wb = Workbook()

    # Sheet 1: Forecast Summary
    ws_forecast = wb.active
    ws_forecast.title = "Forecast Summary"

    headers = list(forecast_df.columns)
    ws_forecast.append(headers)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for col_idx in range(1, len(headers) + 1):
        cell = ws_forecast.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for _, row in forecast_df.iterrows():
        ws_forecast.append([row[col] for col in headers])

    for col in ws_forecast.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws_forecast.column_dimensions[col[0].column_letter].width = max_len + 4

    # Sheet 2: Cleaned Sales Data
    ws_sales = wb.create_sheet(title="Cleaned Sales")
    sales_headers = list(sales_df.columns)
    ws_sales.append(sales_headers)

    for col_idx in range(1, len(sales_headers) + 1):
        cell = ws_sales.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for _, row in sales_df.iterrows():
        ws_sales.append([row[col] for col in sales_headers])

    for col in ws_sales.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws_sales.column_dimensions[col[0].column_letter].width = max_len + 4

    wb.save(output_path)
    return output_path


if __name__ == "__main__":
    saved_file = export_forecast_excel()
    print(f"Exported Excel report to {saved_file}")