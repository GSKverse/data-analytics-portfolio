"""
Load the maintenance data into SQLite, run the KPI queries in sql/,
save result tables to outputs/ and draw the charts in images/.

Run:
    python python/generate_data.py
    python python/analysis.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

from svgchart import bar_chart, line_chart

ROOT = Path(__file__).resolve().parents[1]


def load_queries(sql_file: Path) -> dict:
    """Split a .sql file into {name: query} using '-- name:' tags."""
    text = sql_file.read_text()
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def main() -> None:
    con = sqlite3.connect(":memory:")
    con.executescript((ROOT / "sql/01_schema.sql").read_text())
    pd.read_csv(ROOT / "data/equipment.csv").to_sql(
        "equipment", con, if_exists="append", index=False)
    pd.read_csv(ROOT / "data/work_orders.csv").to_sql(
        "work_orders", con, if_exists="append", index=False)

    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    results = {}
    for name, q in load_queries(ROOT / "sql/02_kpi_queries.sql").items():
        df = pd.read_sql_query(q, con)
        df.to_csv(out / f"{name}.csv", index=False)
        results[name] = df
        print(f"\n== {name} ==\n{df.to_string(index=False)}")

    img = ROOT / "images"
    img.mkdir(exist_ok=True)
    kpi = results["kpi_by_device_type"]
    bar_chart(img / "mtbf_by_device.svg",
              [t.replace(" ", "\u00a0") for t in kpi.device_type],
              kpi.mtbf_hours.tolist(),
              "Mean Time Between Failures by Device Type",
              ylabel="MTBF (hours)")

    m = results["monthly_trend"]
    line_chart(img / "monthly_workorders.svg",
               [s[5:] for s in m.month],
               {"Breakdowns (corrective work orders)": m.breakdowns.tolist()},
               "Monthly Equipment Breakdowns, 2025", ylabel="Breakdowns",
               xlabel="Month")

    d = results["department_cost_rank"]
    bar_chart(img / "cost_by_department.svg", d.department.tolist(),
              d.cost_usd.tolist(), "Maintenance Cost by Department (USD)",
              ylabel="USD", color="#0891b2", value_fmt="${:,.0f}")


if __name__ == "__main__":
    main()
