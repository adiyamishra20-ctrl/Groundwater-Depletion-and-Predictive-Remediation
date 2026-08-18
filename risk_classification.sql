-- PostgreSQL implementation of automated groundwater risk classification.
-- Expected input table: groundwater_forecast_metrics
--
-- Columns:
-- block_id TEXT PRIMARY KEY
-- latest_level_m NUMERIC
-- forecast_mean_m NUMERIC
-- depletion_pct_36m NUMERIC
-- risk_category TEXT
-- remediation_priority TEXT
-- priority_rank INTEGER

CREATE TABLE IF NOT EXISTS groundwater_forecast_metrics (
    block_id TEXT PRIMARY KEY,
    latest_level_m NUMERIC NOT NULL,
    forecast_mean_m NUMERIC NOT NULL,
    depletion_pct_36m NUMERIC,
    risk_category TEXT,
    remediation_priority TEXT,
    priority_rank INTEGER
);

CREATE OR REPLACE PROCEDURE classify_groundwater_risk(
    p_low_threshold NUMERIC DEFAULT 5,
    p_moderate_threshold NUMERIC DEFAULT 12,
    p_high_threshold NUMERIC DEFAULT 20
)
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE groundwater_forecast_metrics
    SET
        depletion_pct_36m =
            CASE
                WHEN latest_level_m = 0 THEN 0
                ELSE ((latest_level_m - forecast_mean_m) / latest_level_m) * 100
            END,
        risk_category =
            CASE
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_low_threshold
                    THEN 'Low'
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_moderate_threshold
                    THEN 'Moderate'
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_high_threshold
                    THEN 'High'
                ELSE 'Critical'
            END,
        remediation_priority =
            CASE
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_low_threshold
                    THEN 'Routine monitoring + conservation'
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_moderate_threshold
                    THEN 'Preventive recharge + extraction monitoring'
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_high_threshold
                    THEN 'Recharge + demand management'
                ELSE 'Immediate intervention + intensive monitoring'
            END,
        priority_rank =
            CASE
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_low_threshold THEN 4
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_moderate_threshold THEN 3
                WHEN ((latest_level_m - forecast_mean_m) / NULLIF(latest_level_m,0)) * 100 <= p_high_threshold THEN 2
                ELSE 1
            END;
END;
$$;

-- Run after loading/updating forecast metrics:
-- CALL classify_groundwater_risk();
