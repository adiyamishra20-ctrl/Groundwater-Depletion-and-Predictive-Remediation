# Tableau Dashboard Build Guide

## Data source

Connect Tableau to:

`tableau/dashboard_data.csv`

The data contains both historical and forecast observations. Use `series_type` to distinguish them.

## Dashboard 1 — Risk Overview

**Chart:** horizontal bar chart

- Rows: `risk_category`
- Columns: `COUNTD(block_id)`
- Color: `risk_category`
- Sort descending

Add KPI cards:

- Total blocks
- Critical blocks
- High-risk blocks
- Average projected depletion %

## Dashboard 2 — Forecast Trajectories

**Chart:** line chart

- Columns: `date`
- Rows: `level_m`
- Color: `series_type`
- Detail: `block_name`
- Filter: `block_name`
- Add `risk_category` as a filter

Historical observations appear up to the cutoff date; forecast values continue for 36 months.

## Dashboard 3 — Risk Matrix

**Chart:** scatter plot

- Columns: `latest_level_m`
- Rows: `depletion_pct_36m`
- Detail: `block_name`
- Color: `risk_category`
- Size: `priority_rank` (reverse the size scale if desired)

Add a reference line at 5%, 12% and 20% depletion.

## Dashboard 4 — Remediation Priority

Use a text table:

- Block
- Zone
- Latest level
- 36-month projected depletion
- Risk
- Remediation priority

Sort by `priority_rank` ascending.

## Suggested dashboard layout

```text
+------------------------------------------------------+
| GROUNDWATER RISK MONITOR                             |
| Total Blocks | Critical | High | Avg Depletion      |
+--------------------------+---------------------------+
| Risk Distribution        | Forecast Trajectory       |
|                          |                           |
+--------------------------+---------------------------+
| Risk Matrix              | Remediation Priority     |
|                          |                           |
+--------------------------+---------------------------+
```

## Important note

Do not present the synthetic dataset as measured groundwater data. Replace it with validated monitoring data and recalibrate thresholds before making operational recommendations.
