"""Risk classification and remediation prioritization."""
import pandas as pd
import numpy as np


def classify_depletion(depletion_pct: float, thresholds=None) -> str:
    thresholds = thresholds or {"Low": 5, "Moderate": 12, "High": 20}
    if depletion_pct <= thresholds["Low"]:
        return "Low"
    if depletion_pct <= thresholds["Moderate"]:
        return "Moderate"
    if depletion_pct <= thresholds["High"]:
        return "High"
    return "Critical"


def build_risk_summary(raw: pd.DataFrame, forecast: pd.DataFrame, thresholds=None) -> pd.DataFrame:
    thresholds = thresholds or {"Low": 5, "Moderate": 12, "High": 20}
    latest = (raw.sort_values("date")
                .groupby("block_id", as_index=False)
                .tail(1)
                .set_index("block_id"))
    mean_fc = forecast.groupby("block_id", as_index=False)["forecast"].mean()
    min_fc = forecast.groupby("block_id", as_index=False)["forecast"].min()
    summary = mean_fc.merge(min_fc, on="block_id", suffixes=("_mean","_min"))
    summary["latest_level_m"] = summary["block_id"].map(latest["groundwater_level_m"])
    summary["depletion_pct_36m"] = (
        (summary["latest_level_m"] - summary["forecast_mean"])
        / summary["latest_level_m"] * 100
    )
    summary["risk_category"] = summary["depletion_pct_36m"].apply(
        lambda x: classify_depletion(x, thresholds)
    )
    priority = {"Critical": 1, "High": 2, "Moderate": 3, "Low": 4}
    summary["priority_rank"] = summary["risk_category"].map(priority)
    summary["remediation_priority"] = summary["risk_category"].map({
        "Critical": "Immediate intervention + intensive monitoring",
        "High": "Recharge + demand management",
        "Moderate": "Preventive recharge + extraction monitoring",
        "Low": "Routine monitoring + conservation"
    })
    meta = raw[["block_id","block_name","state","zone"]].drop_duplicates("block_id")
    summary = summary.merge(meta, on="block_id", how="left")
    return summary.sort_values(["priority_rank","depletion_pct_36m"], ascending=[True,False])


def build_tableau_data(raw: pd.DataFrame, forecast: pd.DataFrame, summary: pd.DataFrame) -> pd.DataFrame:
    hist = raw.rename(columns={"groundwater_level_m":"level_m"}).copy()
    hist["series_type"] = "Historical"
    hist["forecast"] = np.nan
    hist["lower_ci"] = np.nan
    hist["upper_ci"] = np.nan

    fc = forecast.rename(columns={"forecast":"level_m"}).copy()
    fc["series_type"] = "Forecast"

    out = pd.concat([hist, fc], ignore_index=True)
    out = out.merge(summary[["block_id","depletion_pct_36m","risk_category","priority_rank","remediation_priority"]],
                    on="block_id", how="left")
    return out.sort_values(["block_id","date"])
