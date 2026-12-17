import sqlite3
from flask import Flask, render_template, send_file

app = Flask(__name__)


def get_forecasts(db_path: str = "inventory.db"):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("SELECT * FROM forecast_summary").fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


@app.route("/")
def home():
    forecasts = get_forecasts()
    total_products = len(forecasts)
    return render_template(
        "index.html",
        forecasts=forecasts,
        total_products=total_products,
    )


@app.route("/download-report")
def download_report():
    return send_file("inventory_forecast_report.xlsx", as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)