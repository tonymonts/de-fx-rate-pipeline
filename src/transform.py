import pandas as pd

def parse_fx_to_dataframe(raw_data: dict, from_ccy: str, to_ccy: str) -> pd.DataFrame:
    """
    Parses Alpha Vantage FX_DAILY response into a typed DataFrame.
    Adds engineered columns: daily_return, 7d_rolling_avg_close.
    """
    time_series = raw_data.get("Time Series FX (Daily)", {})

    if not time_series:
        raise ValueError("No time series data found in API response.")

    records = []
    for date_str, values in time_series.items():
        records.append({
            "date":         pd.to_datetime(date_str),
            "from_currency": from_ccy,
            "to_currency":   to_ccy,
            "open":         float(values["1. open"]),
            "high":         float(values["2. high"]),
            "low":          float(values["3. low"]),
            "close":        float(values["4. close"])
        })

    df = pd.DataFrame(records).sort_values("date").reset_index(drop=True)

    # Engineer features — this is what separates DE from data entry
    df["daily_return_pct"] = df["close"].pct_change() * 100
    df["7d_rolling_avg_close"] = df["close"].rolling(window=7).mean()
    df["spread"] = df["high"] - df["low"]

    print(f"[TRANSFORM] {len(df)} rows parsed. Columns: {list(df.columns)}")
    return df