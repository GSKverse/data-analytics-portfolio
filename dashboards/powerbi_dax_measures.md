# Power BI – DAX Measures

Model: `equipment` (1) → (*) `work_orders` on `equipment_id`, plus a `Date` table
marked as a date table and related to `work_orders[opened_date]`.

```dax
Total Work Orders = COUNTROWS ( work_orders )

Breakdowns =
CALCULATE ( [Total Work Orders], work_orders[wo_type] = "Corrective" )

Total Downtime (h) = SUM ( work_orders[downtime_hours] )

Device Count = DISTINCTCOUNT ( equipment[equipment_id] )

Period Hours =
[Device Count] * 24 * COUNTROWS ( 'Date' )

Availability % =
DIVIDE ( [Period Hours] - [Total Downtime (h)], [Period Hours] )

MTBF (h) =
DIVIDE ( [Period Hours] - [Total Downtime (h)], [Breakdowns] )

MTTR (h) =
DIVIDE (
    CALCULATE ( [Total Downtime (h)], work_orders[wo_type] = "Corrective" ),
    [Breakdowns]
)

Preventive Share % =
DIVIDE (
    CALCULATE ( [Total Work Orders], work_orders[wo_type] = "Preventive" ),
    [Total Work Orders]
)

Repair Cost = SUM ( work_orders[cost_usd] )

Repair Cost MoM % =
VAR cur  = [Repair Cost]
VAR prev = CALCULATE ( [Repair Cost], DATEADD ( 'Date'[Date], -1, MONTH ) )
RETURN DIVIDE ( cur - prev, prev )

Device Age (yrs) =
AVERAGEX ( equipment, YEAR ( TODAY () ) - equipment[install_year] )
```

## Report pages

| Page | Visuals |
|------|---------|
| Overview | KPI cards (Availability %, MTBF, MTTR, Repair Cost), monthly breakdown line |
| Device Reliability | MTBF bar by device type, age vs. breakdowns scatter |
| Cost | Cost by department (bar), MoM % change, top 10 problem devices (table) |
