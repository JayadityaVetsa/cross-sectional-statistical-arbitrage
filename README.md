# Cross-Sectional Statistical Arbitrage

A Python research project for testing a market-neutral residual mean-reversion strategy on groups of liquid U.S. stocks. It includes data ingestion, feature engineering, portfolio construction, transaction-cost-aware backtesting, validation utilities, tests, and a Streamlit dashboard.

This repository is intended for research and education. Its signals are not personalized investment advice.

## Strategy

The baseline strategy:

1. downloads adjusted daily prices from Yahoo Finance;
2. estimates each stock's return relative to SPY-derived market factors;
3. measures whether the residual return is unusually high or low;
4. ranks stocks within the selected universe;
5. buys the highest mean-reversion scores and shorts the lowest;
6. holds a dollar-neutral portfolio and deducts transaction costs and slippage.

The model compares stocks with one another. A universe of related companies is generally more meaningful than a single ticker or a mixture of unrelated industries.

## Example Universe

The default research example is a liquid U.S. consumer-staples basket:

```text
KO, PEP, PG, CL, KMB, GIS, KHC, MDLZ
```

Using a 60-trading-day signal, two positions per side, monthly rebalancing, 5 basis points of transaction costs, and 2 basis points of slippage, the cached June 2026 research run produced:

| Period | Net return | Sharpe | Maximum drawdown |
| --- | ---: | ---: | ---: |
| 2020-2022 | 13.0% | 0.71 | -6.9% |
| 2023-latest data | 31.6% | 1.16 | -7.4% |
| Full period | 48.7% | 0.97 | -7.4% |

These figures are historical simulations, not forecasts. The universe and settings were compared with alternatives, so selection bias remains a material limitation.

## Installation

Python 3.11 or newer and [uv](https://docs.astral.sh/uv/) are recommended.

```bash
uv sync --extra dev
uv run python scripts/prepare_data.py
uv run pytest
uv run streamlit run app/streamlit_app.py
```

Open `http://localhost:8501` unless Streamlit reports a different port.

## Dashboard

The Streamlit app provides:

- preset and custom stock universes;
- plain-language signal explanations;
- ticker-level signal history;
- ranked long and short candidates;
- net equity, drawdown, turnover, and cost charts;
- metric help icons and a beginner glossary;
- links to the academic research behind the implementation.

## Reproduce Universe Comparisons

```bash
uv run python scripts/benchmark_universes.py
```

The script compares several economically related stock groups using slower monthly rebalancing. Data downloads are cached under `data/raw/` and are excluded from Git.

## Project Structure

```text
app/                 Streamlit dashboard
scripts/             Data preparation and benchmark commands
src/stat_arb/        Research and backtesting package
tests/               Unit and integration tests
data/raw/            Local market-data cache, excluded from Git
data/processed/      Generated research outputs, excluded from Git
```

## Research Limitations

- The current model is a simple baseline, not a production trading system.
- Yahoo Finance data is convenient but not institutional-grade.
- The universe uses current constituents and therefore has survivorship and selection bias.
- Short availability, borrow fees, taxes, market impact, and execution delays are not modeled.
- SPY-derived factors do not fully neutralize sector, style, or company-specific risk.
- Testing many universes or settings increases the chance of finding a result that will not persist.
- A stronger evaluation would use a frozen universe, truly held-out dates, and additional factor and capacity controls.

See [RESEARCH.md](RESEARCH.md) for academic references and [ARCHITECTURE.md](ARCHITECTURE.md) for implementation details.
