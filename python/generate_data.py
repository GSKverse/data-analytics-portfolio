"""
Generate a synthetic hospital medical-equipment maintenance dataset.

The data is simulated (no real hospital or patient data) so the whole
pipeline can be shared publicly and re-run by anyone.

Output:
    data/equipment.csv    one row per device
    data/work_orders.csv  one row per maintenance work order
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_DEVICES = 120
START, END = "2025-01-01", "2025-12-31"

DEVICE_TYPES = {
    # type: (failure rate per year, mean repair hours, mean repair cost USD)
    "Infusion Pump": (2.2, 6, 350),
    "Patient Monitor": (1.4, 8, 600),
    "Ventilator": (1.1, 14, 1800),
    "Ultrasound": (0.9, 18, 2500),
    "X-Ray": (0.8, 22, 4200),
    "CT Scanner": (0.7, 30, 9500),
}
DEPARTMENTS = ["ICU", "Emergency", "Radiology", "Surgery", "General Ward"]


def make_equipment(rng: np.random.Generator) -> pd.DataFrame:
    types = rng.choice(list(DEVICE_TYPES), size=N_DEVICES,
                       p=[0.30, 0.25, 0.15, 0.12, 0.10, 0.08])
    return pd.DataFrame({
        "equipment_id": [f"EQ{i:04d}" for i in range(1, N_DEVICES + 1)],
        "device_type": types,
        "department": rng.choice(DEPARTMENTS, size=N_DEVICES),
        "install_year": rng.integers(2012, 2025, size=N_DEVICES),
    })


def make_work_orders(rng: np.random.Generator, eq: pd.DataFrame) -> pd.DataFrame:
    start, end = pd.Timestamp(START), pd.Timestamp(END)
    days = (end - start).days
    rows = []
    for _, dev in eq.iterrows():
        rate, hours, cost = DEVICE_TYPES[dev.device_type]
        age = 2025 - dev.install_year
        rate *= 1 + 0.06 * age                      # older devices fail more
        # corrective (breakdown) work orders
        for _ in range(rng.poisson(rate)):
            opened = start + pd.Timedelta(days=int(rng.integers(0, days)))
            dt = rng.gamma(2.0, hours / 2.0)
            rows.append((dev.equipment_id, "Corrective", opened,
                         round(dt, 1), round(rng.gamma(2.0, cost / 2.0), 2)))
        # planned preventive maintenance, twice a year
        for month in (3, 9):
            opened = pd.Timestamp(2025, month, int(rng.integers(1, 28)))
            rows.append((dev.equipment_id, "Preventive", opened,
                         round(rng.uniform(1, 3), 1),
                         round(rng.uniform(80, 200), 2)))
    wo = pd.DataFrame(rows, columns=["equipment_id", "wo_type", "opened_date",
                                     "downtime_hours", "cost_usd"])
    wo = wo.sort_values("opened_date").reset_index(drop=True)
    wo.insert(0, "wo_id", [f"WO{i:05d}" for i in range(1, len(wo) + 1)])
    return wo


def main() -> None:
    rng = np.random.default_rng(SEED)
    out = Path(__file__).resolve().parents[1] / "data"
    out.mkdir(exist_ok=True)
    eq = make_equipment(rng)
    wo = make_work_orders(rng, eq)
    eq.to_csv(out / "equipment.csv", index=False)
    wo.to_csv(out / "work_orders.csv", index=False)
    print(f"{len(eq)} devices, {len(wo)} work orders -> {out}")


if __name__ == "__main__":
    main()
