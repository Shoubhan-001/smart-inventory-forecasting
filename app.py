import sqlite3
from flask import Flask, render_template

app = Flask(__name__)


def get_forecasts(db_path: str = "inventory.db"):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("SELECT * FROM forecast_summary ORDER BY product_name").fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


@app.route("/")
def home():
    forecasts = get_forecasts()
    return render_template("index.html", forecasts=forecasts)


if __name__ == "__main__":
    app.run(debug=True)