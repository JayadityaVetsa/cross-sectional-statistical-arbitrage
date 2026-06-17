from __future__ import annotations

import pandas as pd


def price_panel(prices: pd.DataFrame, value_col: str = "adj_close") -> pd.DataFrame:
    return (
        prices.pivot(index="date", columns="ticker", values=value_col)
        .sort_index()
        .dropna(how="all")
        .ffill()
    )


def align_returns_and_factors(returns: pd.DataFrame, factors: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    factor_panel = factors.set_index("date").sort_index()
    common = returns.index.intersection(factor_panel.index)
    return returns.loc[common].sort_index(), factor_panel.loc[common].sort_index()


def make_forward_returns(returns: pd.DataFrame, horizon: int = 1) -> pd.DataFrame:
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    return returns.shift(-horizon).rolling(horizon).sum()
