"""End-to-end groundwater risk pipeline."""
from pathlib import Path
import json
import pandas as pd
from forecast import run_forecasts
from classify import build_risk_summary, build_tableau_data

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/groundwater_monthly.csv"
PROCESSED = ROOT / "data/processed"
TABLEAU = ROOT / "tableau"

def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    TABLEAU.mkdir(parents=True, exist_ok=True)
    with open(ROOT / "src/config.json", encoding="utf-8") as f:
        cfg = json.load(f)

    raw = pd.read_csv(RAW, parse_dates=["date"])
    forecast = run_forecasts(
        str(RAW),
        str(PROCESSED / "forecast_by_month.csv"),
        horizon=cfg["forecast_horizon_months"],
        order=tuple(cfg["arima_order"]),
    )
    summary = build_risk_summary(raw, forecast, cfg["risk_thresholds_pct"])
    summary.to_csv(PROCESSED / "block_risk_summary.csv", index=False)

    tableau = build_tableau_data(raw, forecast, summary)
    tableau.to_csv(TABLEAU / "dashboard_data.csv", index=False)

    print("Pipeline complete.")
    print(f"Blocks: {summary['block_id'].nunique()}")
    print(summary[["block_id","depletion_pct_36m","risk_category","remediation_priority"]].to_string(index=False))

if __name__ == "__main__":
    main()
