from __future__ import annotations

import pandas as pd

PRICE_COLUMNS = ["date", "ticker", "open", "high", "low", "close", "adj_close", "volume"]
FACTOR_COLUMNS = ["date", "market", "market_5d", "market_20d", "market_vol20"]


def validate_price_frame(df: pd.DataFrame) -> None:
    missing = set(PRICE_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Price frame missing columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("Price frame is empty")
    if df[["date", "ticker", "adj_close"]].isna().any().any():
        raise ValueError("Price frame has null date, ticker, or adj_close values")
    if (df["adj_close"] <= 0).any():
        raise ValueError("Adjusted prices must be positive")


def validate_factor_frame(df: pd.DataFrame) -> None:
    missing = set(FACTOR_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Factor frame missing columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("Factor frame is empty")
    if df[FACTOR_COLUMNS].isna().any().any():
        raise ValueError("Factor frame contains null values")
