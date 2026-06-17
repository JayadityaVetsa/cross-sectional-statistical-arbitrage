# Data

## Price Source

The project downloads daily OHLCV data through `yfinance` and uses adjusted close prices for return calculations.

- Default start date: January 1, 2020
- Benchmark: SPY
- Local price cache: `data/raw/real_prices.csv`
- Local factor cache: `data/raw/real_factors.csv`

The cache files are excluded from Git because they are generated, can become large, and may be refreshed by each user.

## Market Factors

The baseline derives four simple factors from SPY:

- one-day market return;
- five-day market return;
- twenty-day market return;
- annualized twenty-day market volatility.

These factors are used in trailing rolling regressions to estimate the part of each stock's return not explained by broad market behavior.

## Included Universe Presets

The Streamlit app includes several research examples:

- consumer staples;
- large U.S. banks;
- oil and energy;
- semiconductors;
- mega-cap technology.

Users can also enter a custom universe. Related, liquid companies are generally more appropriate for a cross-sectional relative-value model than unrelated stocks.

## Data Quality Limitations

- Yahoo Finance is suitable for demonstrations but not production-grade execution research.
- Historical data can change when corporate-action adjustments are revised.
- Current ticker lists introduce survivorship and selection bias.
- Delisted securities are not included in the preset universes.
- Daily bars cannot model intraday fills, spreads, or market impact accurately.
- A production study should use a point-in-time universe and an institutional data source.

## Refreshing Data

Prepare the default cache:

```bash
uv run python scripts/prepare_data.py
```

In the dashboard, select **Download fresh Yahoo Finance data** to refresh the selected universe.

Generated research outputs are written to `data/processed/` and are also excluded from Git.
