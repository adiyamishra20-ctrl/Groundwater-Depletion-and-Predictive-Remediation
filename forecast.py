"""ARIMA forecasting utilities for block-level groundwater series."""
from pathlib import Path
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA


def forecast_block(series: pd.Series, horizon: int = 36, order=(1, 1, 1)) -> pd.DataFrame:
    """Fit ARIMA and return a forecast dataframe."""
    clean = pd.Series(series).dropna().astype(float).reset_index(drop=True)
    if len(clean) < 24:
        raise ValueError("At least 24 historical observations are required.")
    model = ARIMA(clean, order=order, trend="t", enforce_stationarity=False, enforce_invertibility=False)
    fitted = model.fit()
    pred = fitted.get_forecast(steps=horizon)
    ci = pred.conf_int()
    forecast = pd.DataFrame({
        "forecast": pred.predicted_mean.values,
        "lower_ci": ci.iloc[:, 0].values,
        "upper_ci": ci.iloc[:, 1].values,
    })
    return forecast


def run_forecasts(input_csv: str, output_csv: str, horizon: int = 36, order=(1, 1, 1)) -> pd.DataFrame:
    df = pd.read_csv(input_csv, parse_dates=["date"])
    df = df.sort_values(["block_id", "date"])
    outputs = []
    for block_id, group in df.groupby("block_id"):
        fc = forecast_block(group["groundwater_level_m"], horizon=horizon, order=order)
        last_date = group["date"].max()
        meta = group.iloc[0]
        fc["date"] = pd.date_range(last_date + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
        fc["block_id"] = block_id
        fc["block_name"] = meta["block_name"]
        fc["state"] = meta["state"]
        fc["zone"] = meta["zone"]
        outputs.append(fc)
    result = pd.concat(outputs, ignore_index=True)
    cols = ["date","block_id","block_name","state","zone","forecast","lower_ci","upper_ci"]
    result[cols].to_csv(output_csv, index=False)
    return result
