from __future__ import annotations

import pandas as pd

from stat_arb.data.alignment import align_returns_and_factors, price_panel
from stat_arb.features.engineered import cross_sectional_zscore, rolling_zscore
from stat_arb.features.factors import compute_residual_returns
from stat_arb.features.returns import compute_returns
from stat_arb.features.volatility import rolling_volatility


def build_feature_set(
    prices: pd.DataFrame,
    factors: pd.DataFrame,
    residual_window: int = 60,
    signal_lookback: int = 20,
) -> dict[str, pd.DataFrame]:
    price_wide = price_panel(prices)
    returns = compute_returns(price_wide).dropna(how="all")
    returns, factors_aligned = align_returns_and_factors(returns, factors)
    residuals = compute_residual_returns(returns, factors_aligned, window=residual_window)
    residual_z = rolling_zscore(residuals, signal_lookback)
    signal = -cross_sectional_zscore(residual_z)
    return {
        "prices": price_wide.loc[returns.index],
        "returns": returns,
        "factors": factors_aligned,
        "residuals": residuals,
        "residual_z": residual_z,
        "signal": signal,
        "volatility": rolling_volatility(returns),
    }
