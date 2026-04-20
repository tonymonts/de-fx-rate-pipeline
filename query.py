import duckdb

con = duckdb.connect("output/fx_warehouse.db")

print(con.execute("""
    SELECT
        from_currency,
        to_currency,
        MAX(date)            AS latest_date,
        ROUND(AVG(close), 6) AS avg_close,
        ROUND(AVG(spread), 6) AS avg_daily_spread
    FROM fx_daily
    GROUP BY from_currency, to_currency
    ORDER BY from_currency
""").df().to_string())
