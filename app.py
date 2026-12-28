import sqlite3
from pathlib import Path
from flask import Flask, abort, render_template, send_file

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "inventory.db"
REPORT_PATH = BASE_DIR / "inventory_forecast_report.xlsx"


def get_forecasts(db_path=None):

    if db_path is None:
        db_path = DB_PATH

    db_path = Path(db_path)

    if not db_path.is_file():
        raise FileNotFoundError("Inventory database not found.")

    conn = sqlite3.connect(
        db_path.resolve().as_uri() + "?mode=ro",
        uri=True
    )

    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("SELECT * FROM forecast_summary").fetchall()
        return [dict(row) for row in rows]

    finally:
        conn.close()


@app.route("/")
def home():

    try:
        forecasts = get_forecasts()

    except FileNotFoundError:
        abort(
            503,
            description="Inventory database not found. "
                        "Run clean_and_store.py and forecast_inventory.py first."
        )

    except sqlite3.Error:
        app.logger.exception("Unable to load inventory forecasts")

        abort(
            503,
            description="Inventory forecast data is unavailable. "
                        "Check the database and regenerate the forecasts."
        )

    total_products = len(forecasts)

    healthy_count = sum(
        1 for item in forecasts
        if item["stock_status"] == "Healthy"
    )

    reorder_count = sum(
        1 for item in forecasts
        if item["stock_status"] == "Reorder Soon"
    )

    overstocked_count = sum(
        1 for item in forecasts
        if item["stock_status"] == "Overstocked"
    )

    return render_template(
        "index.html",
        forecasts=forecasts,
        total_products=total_products,
        healthy_count=healthy_count,
        reorder_count=reorder_count,
        overstocked_count=overstocked_count,
    )


@app.route("/download-report")
def download_report():

    if not REPORT_PATH.is_file():
        abort(
            404,
            description="Excel report not found. Run export_report.py first."
        )

    return send_file(REPORT_PATH, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)