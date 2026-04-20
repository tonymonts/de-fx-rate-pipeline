import time
from src.ingest import fetch_fx_daily
from src.transform import parse_fx_to_dataframe
from src.load import load_to_duckdb

PAIRS = [
    ("USD", "GBP"),
    ("EUR", "GBP"),
    ("USD", "EUR"),
]

def run_pipeline():
    print("=" * 50)
    print("FX RATE PIPELINE — STARTING RUN")
    print("=" * 50)

    for from_ccy, to_ccy in PAIRS:
        print(f"\n>>> Processing {from_ccy}/{to_ccy}")
        raw   = fetch_fx_daily(from_ccy, to_ccy)
        df    = parse_fx_to_dataframe(raw, from_ccy, to_ccy)
        load_to_duckdb(df, table_name="fx_daily")
        time.sleep(15)

    print("\n[DONE] Pipeline completed successfully.")

if __name__ == "__main__":
    run_pipeline()