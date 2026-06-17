from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from stat_arb.config import StrategyConfig  # noqa: E402
from stat_arb.research import run_baseline_research  # noqa: E402
from stat_arb.signals.residual_mean_reversion import score_to_trade_direction  # noqa: E402


FREQUENCY_OPTIONS = {
    "Daily": "D",
    "Weekly, Friday": "W-FRI",
    "Monthly": "ME",
}

UNIVERSE_PRESETS = {
    "Consumer staples (research example)": ["KO", "PEP", "PG", "CL", "KMB", "GIS", "KHC", "MDLZ"],
    "Large U.S. banks": ["JPM", "BAC", "C", "WFC", "GS", "MS", "PNC", "USB"],
    "Oil and energy": ["XOM", "CVX", "COP", "EOG", "OXY", "SLB", "MPC", "PSX"],
    "Semiconductors": ["NVDA", "AMD", "AVGO", "QCOM", "TXN", "ADI", "MU", "INTC"],
    "Mega-cap technology": ["AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "NFLX", "TSLA"],
}

PRIMARY_RESEARCH_URL = "https://doi.org/10.1080/14697680903124632"


def parse_symbols(raw_symbols: str) -> list[str]:
    symbols = [symbol.strip().upper() for symbol in raw_symbols.replace("\n", ",").split(",")]
    return list(dict.fromkeys(symbol for symbol in symbols if symbol))


def opportunity_label(score: float, rank: int, total: int) -> tuple[str, str]:
    if score >= 0.5:
        return (
            "Mean-reversion buy candidate",
            "The stock looks unusually weak versus peers after market-factor adjustment.",
        )
    if score <= -0.5:
        return (
            "Short or avoid candidate",
            "The stock looks unusually strong versus peers, so the strategy expects possible cooling.",
        )
    middle = max(1, total // 2)
    if abs(rank - middle) <= 1:
        return ("Neutral", "The signal is close to the middle of the current universe.")
    return ("Watchlist only", "The signal is visible, but not strong enough for the default action threshold.")


def backtest_read(metrics: dict[str, float]) -> tuple[str, str]:
    sharpe = metrics["sharpe"]
    drawdown = metrics["max_drawdown"]
    total_return = metrics["total_return"]
    if sharpe >= 1.0 and total_return > 0 and drawdown > -0.25:
        return "Promising research result", "The backtest is positive, but it still needs out-of-sample testing."
    if sharpe > 0 and total_return > 0:
        return "Mixed but positive", "The idea made money historically, but the risk-adjusted return is modest."
    return "Not investment-ready", "The current settings do not show enough historical evidence."


@st.cache_data(show_spinner=False)
def load_results(
    lookback: int,
    top_n: int,
    rebalance_frequency: str,
    cost_bps: float,
    symbols: tuple[str, ...],
    refresh: bool,
):
    config = StrategyConfig(
        lookback=lookback,
        top_n=top_n,
        rebalance_frequency=rebalance_frequency,
        transaction_cost_bps=cost_bps,
    )
    return run_baseline_research(config, symbols=list(symbols), refresh=refresh)


st.set_page_config(page_title="Cross-Sectional Stat Arb", layout="wide")
st.title("Cross-Sectional Statistical Arbitrage Research Lab")
st.caption(
    "A beginner-friendly research dashboard for ranking stocks by short-term mean-reversion signals."
)

with st.sidebar:
    st.header("Research Setup")
    universe_name = st.selectbox(
        "Universe preset",
        [*UNIVERSE_PRESETS, "Custom"],
        help=(
            "Related companies are usually a better comparison group than a mixture of unrelated sectors."
        ),
    )
    if universe_name == "Custom":
        raw_symbols = st.text_area(
            "Custom stock universe",
            value="KO, PEP, PG, CL, KMB, GIS, KHC, MDLZ",
            help="Enter at least four comma-separated ticker symbols.",
        )
        symbols = parse_symbols(raw_symbols)
    else:
        symbols = UNIVERSE_PRESETS[universe_name]
        st.caption(", ".join(symbols))

    selected_ticker = st.selectbox(
        "Ticker to inspect",
        symbols,
        help="Pick one ticker from the universe to see its latest signal, rank, and history.",
    )
    refresh_data = st.checkbox(
        "Download fresh Yahoo Finance data",
        value=False,
        help="Turn this on when you change the universe or want the newest available cached data.",
    )
    lookback = st.slider(
        "Signal lookback",
        10,
        90,
        60,
        5,
        help="How many trading days define 'normal'. Shorter is more reactive; longer is smoother.",
    )
    top_n_limit = max(1, min(4, len(symbols) // 2 if symbols else 1))
    top_n = st.slider(
        "Long/short names per side",
        1,
        top_n_limit,
        min(2, top_n_limit),
        help="How many strongest buy candidates and strongest short candidates the backtest trades.",
    )
    rebalance_label = st.selectbox(
        "Rebalance schedule",
        list(FREQUENCY_OPTIONS),
        index=2,
        help="How often the portfolio updates its holdings from the latest signal ranks.",
    )
    cost_bps = st.slider(
        "Transaction cost, basis points",
        0.0,
        25.0,
        5.0,
        1.0,
        help="One basis point is 0.01%. Higher costs make the backtest more conservative.",
    )

if len(symbols) < 4:
    st.error("Enter at least four tickers so the model can compare winners and losers cross-sectionally.")
    st.stop()

try:
    with st.spinner("Running research pipeline..."):
        features, result = load_results(
            lookback,
            top_n,
            FREQUENCY_OPTIONS[rebalance_label],
            cost_bps,
            tuple(symbols),
            refresh_data,
        )
except Exception as exc:
    st.error("The research run failed.")
    st.exception(exc)
    st.stop()

signal = features["signal"].dropna(how="all")
if signal.empty:
    st.warning("Not enough history yet to create signals. Try a shorter lookback or earlier start date.")
    st.stop()

latest_date = signal.index[-1]
latest = signal.iloc[-1].sort_values(ascending=False).to_frame("score")
latest["rank"] = range(1, len(latest) + 1)
latest["action"] = score_to_trade_direction(latest["score"])
latest["weight"] = result.weights.reindex(latest.index, axis=1).iloc[-1].T
latest["weight"] = latest["weight"].fillna(0.0)
metrics = result.metrics
verdict, verdict_detail = backtest_read(metrics)

st.info(
    "This is a research tool, not a financial advisor. It looks for relative opportunities inside "
    "the ticker universe you enter, then checks how those rules would have performed historically.",
    icon="ℹ️",
)

cols = st.columns(5)
cols[0].metric(
    "Total return",
    f"{metrics['total_return']:.1%}",
    help="Compounded net return of the backtested long-short strategy after estimated costs.",
)
cols[1].metric(
    "Sharpe",
    f"{metrics['sharpe']:.2f}",
    help="Risk-adjusted return. Above 1.0 is often considered interesting research; higher is better.",
)
cols[2].metric(
    "Max drawdown",
    f"{metrics['max_drawdown']:.1%}",
    help="Worst peak-to-trough loss in the backtest. Smaller losses are easier to survive.",
)
cols[3].metric(
    "Avg turnover",
    f"{metrics['average_turnover']:.1%}",
    help="How much of the portfolio changes on an average day. High turnover makes costs matter more.",
)
cols[4].metric(
    "Total cost",
    f"{metrics['total_cost']:.1%}",
    help="Estimated drag from transaction costs and slippage over the whole backtest.",
)

tab_overview, tab_ticker, tab_signals, tab_backtest, tab_guide = st.tabs(
    ["How It Works", "Ticker Lens", "Ranked Signals", "Backtest", "Beginner Guide"]
)

with tab_overview:
    st.subheader("Suggested starting point")
    st.write(
        "The consumer-staples preset with a 60-day signal and monthly rebalancing was the strongest "
        "of the included research examples in a January 2020 to June 2026 comparison. It also remained "
        "positive in separate 2020-2022 and 2023-latest-data periods. This is historical evidence, not "
        "a guarantee, and choosing it after comparison creates selection bias."
    )

    st.subheader("What you input")
    st.write(
        "Enter a group of tickers, not just one stock. The algorithm compares the stocks against each "
        "other after removing broad market moves using SPY-based factors."
    )

    st.subheader("What the model outputs")
    st.write(
        "A positive score means the strategy sees a potential mean-reversion buy candidate. A negative "
        "score means the strategy sees a possible short, hedge, or avoid candidate. Scores near zero are "
        "usually holds."
    )

    st.subheader("Current research read")
    st.success(f"{verdict}: {verdict_detail}")
    st.dataframe(
        latest[["score", "rank", "action", "weight"]].style.format(
            {"score": "{:.2f}", "weight": "{:.1%}"}
        ),
        width="stretch",
    )

with tab_ticker:
    row = latest.loc[selected_ticker]
    label, explanation = opportunity_label(float(row["score"]), int(row["rank"]), len(latest))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ticker", selected_ticker, help="The stock you selected from the sidebar universe.")
    c2.metric("Latest score", f"{row['score']:.2f}", help="Higher means stronger buy candidate.")
    c3.metric("Universe rank", f"{int(row['rank'])} of {len(latest)}", help="Rank 1 is strongest buy candidate.")
    c4.metric("Backtest weight", f"{row['weight']:.1%}", help="Position used by the latest backtest holdings.")

    st.subheader(label)
    st.write(explanation)
    st.write(
        "Use this as a research prompt: check the company, news, liquidity, earnings dates, and whether "
        "the backtest is strong enough before risking money."
    )

    ticker_signal = signal[selected_ticker].dropna()
    ticker_returns = features["returns"][selected_ticker].dropna()
    st.plotly_chart(
        px.line(ticker_signal, title=f"{selected_ticker} signal history"),
        width="stretch",
    )
    st.plotly_chart(
        px.line((1 + ticker_returns).cumprod(), title=f"{selected_ticker} buy-and-hold growth"),
        width="stretch",
    )

with tab_signals:
    st.subheader(f"Latest ranked signals as of {latest_date:%Y-%m-%d}")
    st.write(
        "The strategy buys the highest scores and shorts the lowest scores at each rebalance. "
        "Everything in the middle is usually ignored."
    )
    st.plotly_chart(
        px.bar(
            latest.reset_index().rename(columns={"index": "ticker"}),
            x="ticker",
            y="score",
            color="action",
            title="Current cross-sectional signal scores",
        ),
        width="stretch",
    )
    st.dataframe(
        latest.style.format({"score": "{:.2f}", "weight": "{:.1%}"}),
        width="stretch",
    )

with tab_backtest:
    st.subheader("How the backtest works")
    st.write(
        "For each historical date, the model calculates signals using only prior data, selects the top "
        "and bottom ranked stocks, applies estimated costs, and compounds the daily portfolio returns."
    )

    equity = (
        result.equity_curve.rename("Equity")
        .reset_index()
        .rename(columns={result.equity_curve.index.name or "index": "Date"})
    )
    drawdown = (
        result.drawdown.rename("Drawdown")
        .reset_index()
        .rename(columns={result.drawdown.index.name or "index": "Date"})
    )
    turnover = (
        result.turnover.rename("Turnover")
        .reset_index()
        .rename(columns={result.turnover.index.name or "index": "Date"})
    )
    st.plotly_chart(px.line(equity, x="Date", y="Equity", title="Net equity curve"), width="stretch")
    st.plotly_chart(px.area(drawdown, x="Date", y="Drawdown", title="Drawdown"), width="stretch")
    st.plotly_chart(px.bar(turnover, x="Date", y="Turnover", title="Portfolio turnover"), width="stretch")

with tab_guide:
    st.subheader("Beginner finance glossary")
    st.markdown(
        """
        - **Cross-sectional**: compares stocks against other stocks on the same date.
        - **Mean reversion**: the idea that unusually weak or strong moves may partially reverse.
        - **Residual return**: the part of a stock return not explained by broad market factors.
        - **Z-score**: how unusual a value is compared with its recent history.
        - **Dollar-neutral**: the long book and short book are the same size, so the strategy tries to reduce market direction risk.
        - **Backtest**: a historical simulation of the trading rules.
        - **Sharpe ratio**: return per unit of volatility. It is useful, but not a guarantee.
        - **Drawdown**: how much the strategy fell from a previous high.
        """
    )
    st.subheader("A practical workflow")
    st.markdown(
        """
        1. Enter a universe of related, liquid tickers.
        2. Inspect the ranked signals and the ticker lens.
        3. Check whether the backtest is profitable after costs.
        4. Treat any Buy/Sell label as a research lead, not an automatic trade.
        5. Do extra fundamental, risk, and news checks before making any real decision.
        """
    )
    st.subheader("Research behind the model")
    st.write(
        "The residual mean-reversion baseline is most closely related to Avellaneda and Lee's "
        "\"Statistical Arbitrage in the U.S. Equities Market.\" The project uses a simplified "
        "SPY-factor and rank-based implementation."
    )
    st.link_button("Open the primary research article", PRIMARY_RESEARCH_URL)
