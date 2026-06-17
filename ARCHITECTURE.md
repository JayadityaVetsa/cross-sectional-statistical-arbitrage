# Architecture

## Pipeline

```text
Yahoo Finance prices
        |
        v
Schema validation and aligned price panel
        |
        v
Daily returns and SPY-derived market factors
        |
        v
Rolling factor regression and residual z-scores
        |
        v
Cross-sectional mean-reversion ranks
        |
        v
Dollar-neutral long-short target weights
        |
        v
Backtest with transaction costs and slippage
        |
        v
Metrics, charts, and Streamlit dashboard
```

## Package Layout

### `src/stat_arb/data`

Downloads, caches, validates, and aligns adjusted daily market data. Local CSV caches are stored under `data/raw/` and excluded from Git.

### `src/stat_arb/features`

Builds returns, volatility, rolling factor residuals, and standardized features. Factor regressions use a trailing window and do not train on future observations.

### `src/stat_arb/signals`

Converts residual z-scores into contrarian scores and ranks stocks within each date's universe.

### `src/stat_arb/portfolio`

Selects the strongest and weakest scores and assigns equal long and short exposure. Gross exposure defaults to 100%, split evenly between both sides.

### `src/stat_arb/backtest`

Simulates rebalancing, applies transaction costs and slippage, and reports returns, volatility, Sharpe ratio, drawdown, turnover, and hit rate. Target weights are shifted before being applied to returns so the signal does not earn the return used to create it.

### `src/stat_arb/validation`

Provides time-ordered walk-forward splits and purged cross-validation index utilities for future model comparisons.

### `app/streamlit_app.py`

Runs the research pipeline and presents universe controls, ticker-level signals, ranked opportunities, backtest charts, metric definitions, limitations, and academic references.

## Research Decisions

- **Frequency:** daily adjusted prices with configurable daily, weekly, or monthly rebalancing.
- **Benchmark factors:** SPY daily return, 5-day return, 20-day return, and 20-day realized volatility.
- **Signal:** negative cross-sectional rank of each stock's rolling residual z-score.
- **Portfolio:** equal-weighted, dollar-neutral, rank-selected long-short book.
- **Costs:** linear transaction-cost and slippage assumptions in basis points.
- **Storage:** CSV caches for transparency and simple local use.

## Boundaries

The project is a research application rather than an order-management or live-execution system. It does not model borrow availability, borrow fees, partial fills, intraday market impact, taxes, corporate fundamentals, or broker integration.
