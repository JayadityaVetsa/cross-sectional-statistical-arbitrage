from __future__ import annotations

import pandas as pd


def rank_cross_section(scores: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for date, row in scores.iterrows():
        clean = row.dropna().sort_values(ascending=False)
        for rank, (ticker, score) in enumerate(clean.items(), start=1):
            rows.append({"date": date, "ticker": ticker, "score": float(score), "rank": rank})
    return pd.DataFrame(rows)


def select_long_short_names(score_row: pd.Series, top_n: int) -> tuple[list[str], list[str]]:
    clean = score_row.dropna().sort_values(ascending=False)
    if len(clean) < top_n * 2:
        return [], []
    longs = clean.head(top_n).index.tolist()
    shorts = clean.tail(top_n).index.tolist()
    return longs, shorts
