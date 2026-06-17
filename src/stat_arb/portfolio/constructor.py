from __future__ import annotations

import pandas as pd


def normalize_weights(weights: pd.Series, gross_target: float = 1.0) -> pd.Series:
    gross = weights.abs().sum()
    if gross == 0 or pd.isna(gross):
        return weights.fillna(0.0)
    return weights / gross * gross_target


def build_dollar_neutral_portfolio(
    scores: pd.DataFrame,
    top_n: int = 2,
    gross_leverage: float = 1.0,
    max_abs_weight: float | None = None,
) -> pd.DataFrame:
    weights = pd.DataFrame(0.0, index=scores.index, columns=scores.columns)
    side_gross = gross_leverage / 2
    for date, row in scores.iterrows():
        clean = row.dropna().sort_values(ascending=False)
        if len(clean) < top_n * 2:
            continue
        longs = clean.head(top_n).index
        shorts = clean.tail(top_n).index
        weights.loc[date, longs] = side_gross / top_n
        weights.loc[date, shorts] = -side_gross / top_n
        if max_abs_weight is not None:
            weights.loc[date] = weights.loc[date].clip(-max_abs_weight, max_abs_weight)
            weights.loc[date] = normalize_weights(weights.loc[date], gross_leverage)
    return weights
