# FX Rate Pipeline

A batch ELT pipeline that pulls FX OHLC rates from Alpha Vantage, transforms with Pandas, loads into DuckDB, and visualises with Streamlit.

## Tech Stack

| Layer | Tool |
|-------|------|
| Ingest | Python + Requests |
| Transform | Pandas |
| Warehouse | DuckDB |
| Orchestration | Python (main.py) |
| Dashboard | Streamlit + Plotly |

## Setup

```bash
pip install -r requirements.txt
# add your Alpha Vantage API key to .env
echo "FX_API_KEY=your_key_here" > .env
```

## Run

```bash
python3 main.py                 # full pipeline run
python3 query.py                # CLI summary table
streamlit run dashboard.py      # interactive dashboard → http://localhost:8501
```

## Stages

| Stage | File | Description |
|-------|------|-------------|
| Ingest | `src/ingest.py` | Pull OHLC rates from Alpha Vantage FX_DAILY |
| Transform | `src/transform.py` | Parse, type-cast, engineer daily_return & 7d rolling avg |
| Load | `src/load.py` | Upsert into DuckDB `fx_daily` table |
| Query | `output/report.sql` | Aggregation queries |
| Dashboard | `dashboard.py` | Streamlit + Plotly interactive UI |

## Schema — `fx_daily`

| Column | Type | Description |
|--------|------|-------------|
| date | DATE | Trading date |
| from_currency | VARCHAR | Base currency |
| to_currency | VARCHAR | Quote currency |
| open / high / low / close | DOUBLE | OHLC prices |
| daily_return_pct | DOUBLE | `pct_change(close) * 100` |
| 7d_rolling_avg_close | DOUBLE | 7-day rolling mean of close |
| spread | DOUBLE | `high - low` intraday spread |
