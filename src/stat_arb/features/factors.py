from __future__ import annotations

import numpy as np
import pandas as pd


def compute_residual_returns(
    returns: pd.DataFrame,
    factors: pd.DataFrame,
    factor_cols: list[str] | None = None,
    window: int = 60,
) -> pd.DataFrame:
    """Rolling one-step residuals from returns regressed on real benchmark factors."""

    factor_cols = factor_cols or ["market", "market_5d", "market_20d", "market_vol20"]
    x_all = factors[factor_cols]
    residuals = pd.DataFrame(index=returns.index, columns=returns.columns, dtype=float)

    for end_idx in range(window, len(returns)):
        train_slice = slice(end_idx - window, end_idx)
        x_train = x_all.iloc[train_slice].to_numpy()
        x_today = x_all.iloc[[end_idx]].to_numpy()
        x_train = np.column_stack([np.ones(len(x_train)), x_train])
        x_today = np.column_stack([np.ones(len(x_today)), x_today])
        for ticker in returns.columns:
            y_train = returns[ticker].iloc[train_slice].to_numpy()
            if np.isnan(y_train).any() or np.isnan(x_train).any():
                continue
            beta, *_ = np.linalg.lstsq(x_train, y_train, rcond=None)
            fitted = float((x_today @ beta).item())
            residuals.iat[end_idx, residuals.columns.get_loc(ticker)] = returns[ticker].iat[end_idx] - fitted

    return residuals
