import pandas as pd


def residual_mean_reversion_signal(residual_zscores: pd.DataFrame) -> pd.DataFrame:
    return -residual_zscores


def score_to_trade_direction(
    scores: pd.Series,
    long_threshold: float = 0.5,
    short_threshold: float = -0.5,
) -> pd.Series:
    direction = pd.Series("Hold", index=scores.index)
    direction[scores >= long_threshold] = "Buy"
    direction[scores <= short_threshold] = "Sell"
    return direction
