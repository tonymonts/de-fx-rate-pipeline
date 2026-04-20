import duckdb
import pandas as pd

DB_PATH = "output/fx_warehouse.db"

def load_to_duckdb(df: pd.DataFrame, table_name: str = "fx_daily") -> None:
    """
    Writes transformed DataFrame to DuckDB.
    Uses INSERT OR REPLACE logic to keep the table idempotent —
    re-running the pipeline never creates duplicate rows.
    """
    con = duckdb.connect(DB_PATH)

    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            date                  DATE,
            from_currency         VARCHAR,
            to_currency           VARCHAR,
            open                  DOUBLE,
            high                  DOUBLE,
            low                   DOUBLE,
            close                 DOUBLE,
            daily_return_pct      DOUBLE,
            "7d_rolling_avg_close" DOUBLE,
            spread                DOUBLE,
            PRIMARY KEY (date, from_currency, to_currency)
        )
    """)

    # Stage into temp table then merge — idempotent upsert pattern
    con.register("staged", df)
    con.execute(f"""
        INSERT OR REPLACE INTO {table_name}
        SELECT * FROM staged
    """)

    row_count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    print(f"[LOAD] {table_name} → {row_count} total rows in DuckDB.")
    con.close()