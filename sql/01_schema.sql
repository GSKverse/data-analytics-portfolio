-- Schema for the medical-equipment maintenance dataset (SQLite / ANSI SQL)

DROP TABLE IF EXISTS work_orders;
DROP TABLE IF EXISTS equipment;

CREATE TABLE equipment (
    equipment_id  TEXT PRIMARY KEY,
    device_type   TEXT NOT NULL,
    department    TEXT NOT NULL,
    install_year  INTEGER NOT NULL
);

CREATE TABLE work_orders (
    wo_id           TEXT PRIMARY KEY,
    equipment_id    TEXT NOT NULL REFERENCES equipment(equipment_id),
    wo_type         TEXT NOT NULL CHECK (wo_type IN ('Corrective', 'Preventive')),
    opened_date     DATE NOT NULL,
    downtime_hours  REAL NOT NULL,
    cost_usd        REAL NOT NULL
);

CREATE INDEX idx_wo_equipment ON work_orders(equipment_id);
CREATE INDEX idx_wo_date      ON work_orders(opened_date);
