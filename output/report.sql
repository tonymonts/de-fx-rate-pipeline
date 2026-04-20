-- Latest rate for each currency pair
SELECT
    date,
    base,
    currency,
    rate
FROM fx_rates
QUALIFY ROW_NUMBER() OVER (PARTITION BY base, currency ORDER BY date DESC) = 1
ORDER BY currency;

-- Daily average rate per currency
SELECT
    date,
    base,
    currency,
    AVG(rate)   AS avg_rate,
    MIN(rate)   AS min_rate,
    MAX(rate)   AS max_rate
FROM fx_rates
GROUP BY 1, 2, 3
ORDER BY date DESC, currency;

-- Strongest / weakest currencies vs base (latest snapshot)
WITH latest AS (
    SELECT base, currency, rate, date
    FROM fx_rates
    QUALIFY ROW_NUMBER() OVER (PARTITION BY base, currency ORDER BY date DESC) = 1
)
SELECT
    base,
    currency,
    rate,
    RANK() OVER (PARTITION BY base ORDER BY rate ASC)  AS strongest_rank,
    RANK() OVER (PARTITION BY base ORDER BY rate DESC) AS weakest_rank
FROM latest
ORDER BY strongest_rank;
