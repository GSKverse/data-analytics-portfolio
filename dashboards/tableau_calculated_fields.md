# Tableau – Calculated Fields

Data source: `equipment.csv` joined to `work_orders.csv` on `Equipment Id`.

```
// Is Breakdown
[Wo Type] = "Corrective"

// Breakdowns
SUM(IF [Is Breakdown] THEN 1 ELSE 0 END)

// Devices (LOD)
{ FIXED : COUNTD([Equipment Id]) }

// Availability %
1 - SUM([Downtime Hours]) / (MIN([Devices]) * 8760)

// MTBF (hours)
(MIN([Devices]) * 8760 - SUM([Downtime Hours])) / [Breakdowns]

// Device Age
YEAR(TODAY()) - [Install Year]

// Age Band
IF [Device Age] >= 10 THEN "10+ yrs"
ELSEIF [Device Age] >= 5 THEN "5-9 yrs"
ELSE "0-4 yrs" END

// Breakdowns per Device (LOD)
{ FIXED [Equipment Id] : SUM(IF [Is Breakdown] THEN 1 ELSE 0 END) }

// Replacement Flag
IF [Breakdowns per Device] >= 3 AND [Device Age] >= 8
THEN "Review for replacement" ELSE "OK" END
```

## Dashboard layout

1. KPI banner: Availability %, MTBF, total repair cost
2. Map of breakdowns by department (highlight table)
3. Age Band × Device Type heatmap of breakdowns per device
4. Replacement-review list filtered by `Replacement Flag`
