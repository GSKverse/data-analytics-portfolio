-- KPI queries for medical-equipment reliability.
-- Each query is separated by a "-- name:" tag so python/analysis.py can run them.

-- name: kpi_by_device_type
-- MTBF = operating hours / number of failures; availability = uptime / total time
WITH failures AS (
    SELECT e.device_type,
           COUNT(DISTINCT e.equipment_id)                      AS devices,
           SUM(CASE WHEN w.wo_type = 'Corrective' THEN 1 ELSE 0 END) AS failures,
           SUM(w.downtime_hours)                               AS downtime_h,
           SUM(w.cost_usd)                                     AS cost_usd
    FROM equipment e
    LEFT JOIN work_orders w ON w.equipment_id = e.equipment_id
    GROUP BY e.device_type
)
SELECT device_type,
       devices,
       failures,
       ROUND((devices * 8760.0 - downtime_h) / NULLIF(failures, 0), 0) AS mtbf_hours,
       ROUND(100.0 * (1 - downtime_h / (devices * 8760.0)), 2)         AS availability_pct,
       ROUND(cost_usd, 0)                                               AS total_cost_usd
FROM failures
ORDER BY mtbf_hours;

-- name: monthly_trend
SELECT strftime('%Y-%m', opened_date)                               AS month,
       SUM(CASE WHEN wo_type = 'Corrective' THEN 1 ELSE 0 END)      AS breakdowns,
       SUM(CASE WHEN wo_type = 'Preventive' THEN 1 ELSE 0 END)      AS preventive,
       ROUND(SUM(downtime_hours), 1)                                AS downtime_hours
FROM work_orders
GROUP BY month
ORDER BY month;

-- name: department_cost_rank
-- Window function: rank departments by repair cost and show share of total
SELECT e.department,
       ROUND(SUM(w.cost_usd), 0)                                     AS cost_usd,
       RANK() OVER (ORDER BY SUM(w.cost_usd) DESC)                   AS cost_rank,
       ROUND(100.0 * SUM(w.cost_usd) / SUM(SUM(w.cost_usd)) OVER (), 1) AS pct_of_total
FROM work_orders w
JOIN equipment e ON e.equipment_id = w.equipment_id
GROUP BY e.department
ORDER BY cost_rank;

-- name: top_problem_devices
-- Devices with 3+ breakdowns: candidates for replacement review
SELECT e.equipment_id, e.device_type, e.department, e.install_year,
       COUNT(*)                     AS breakdowns,
       ROUND(SUM(w.downtime_hours), 1) AS downtime_hours,
       ROUND(SUM(w.cost_usd), 0)    AS repair_cost_usd
FROM work_orders w
JOIN equipment e ON e.equipment_id = w.equipment_id
WHERE w.wo_type = 'Corrective'
GROUP BY e.equipment_id
HAVING COUNT(*) >= 3
ORDER BY breakdowns DESC, repair_cost_usd DESC
LIMIT 10;
