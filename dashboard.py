import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

DB_PATH = "output/fx_warehouse.db"

st.set_page_config(
    page_title="FX Rate Pipeline Dashboard",
    page_icon="📈",
    layout="wide"
)

@st.cache_data
def load_data():
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute("SELECT * FROM fx_daily ORDER BY date").df()
    con.close()
    return df

df = load_data()

# ── HEADER ──────────────────────────────────────────────────────────────────
st.title("FX Rate Data Pipeline")
st.caption("Batch pipeline → Alpha Vantage API → DuckDB warehouse → Streamlit layer")

# ── SIDEBAR CONTROLS ────────────────────────────────────────────────────────
st.sidebar.header("Filters")

pairs = df[["from_currency", "to_currency"]].drop_duplicates()
pair_labels = [f"{r.from_currency}/{r.to_currency}" for _, r in pairs.iterrows()]
selected_pair = st.sidebar.selectbox("Currency Pair", pair_labels)

from_ccy, to_ccy = selected_pair.split("/")

filtered = df[
    (df["from_currency"] == from_ccy) &
    (df["to_currency"]   == to_ccy)
].copy()

# ── KPI METRICS ROW ─────────────────────────────────────────────────────────
latest    = filtered.iloc[-1]
prev      = filtered.iloc[-2]
delta_cls = round(latest["close"] - prev["close"], 6)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest Close",    f"{latest['close']:.6f}",               f"{delta_cls:+.6f}")
col2.metric("7d Rolling Avg",  f"{latest['7d_rolling_avg_close']:.6f}")
col3.metric("Daily Return %",  f"{latest['daily_return_pct']:.4f}%")
col4.metric("Intraday Spread", f"{latest['spread']:.6f}")

st.divider()

# ── CLOSE PRICE CHART ───────────────────────────────────────────────────────
st.subheader(f"Close Price — {selected_pair}")

fig_close = go.Figure()
fig_close.add_trace(go.Scatter(
    x=filtered["date"],
    y=filtered["close"],
    name="Close",
    line=dict(color="#4C9BE8", width=2)
))
fig_close.add_trace(go.Scatter(
    x=filtered["date"],
    y=filtered["7d_rolling_avg_close"],
    name="7d Rolling Avg",
    line=dict(color="#F4A261", width=2, dash="dash")
))
fig_close.update_layout(
    height=380,
    margin=dict(l=0, r=0, t=20, b=0),
    legend=dict(orientation="h", yanchor="bottom", y=1.02)
)
st.plotly_chart(fig_close, width="stretch")

# ── DAILY RETURN + SPREAD SIDE BY SIDE ──────────────────────────────────────
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Daily Return %")
    fig_return = px.bar(
        filtered,
        x="date",
        y="daily_return_pct",
        color="daily_return_pct",
        color_continuous_scale=["#E63946", "#FFFFFF", "#2DC653"],
        color_continuous_midpoint=0
    )
    fig_return.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=20, b=0),
        showlegend=False
    )
    st.plotly_chart(fig_return, width="stretch")

with col_right:
    st.subheader("Intraday Spread")
    fig_spread = px.area(
        filtered,
        x="date",
        y="spread",
        color_discrete_sequence=["#9B5DE5"]
    )
    fig_spread.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig_spread, width="stretch")

# ── CROSS-PAIR COMPARISON TABLE ─────────────────────────────────────────────
st.divider()
st.subheader("Cross-Pair Summary")

summary = df.groupby(["from_currency", "to_currency"]).agg(
    latest_date    = ("date", "max"),
    avg_close      = ("close", "mean"),
    avg_spread     = ("spread", "mean"),
    avg_return_pct = ("daily_return_pct", "mean"),
    total_rows     = ("close", "count")
).reset_index().round(6)

st.dataframe(summary, width="stretch", hide_index=True)

# ── RAW DATA EXPANDER ────────────────────────────────────────────────────────
with st.expander("Raw Data"):
    st.dataframe(
        filtered.sort_values("date", ascending=False),
        width="stretch",
        hide_index=True
    )
