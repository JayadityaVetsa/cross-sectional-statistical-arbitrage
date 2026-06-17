from __future__ import annotations

import pandas as pd


def walk_forward_splits(
    dates: pd.DatetimeIndex,
    train_size: int,
    test_size: int,
    step_size: int | None = None,
) -> list[tuple[pd.DatetimeIndex, pd.DatetimeIndex]]:
    if train_size <= 0 or test_size <= 0:
        raise ValueError("train_size and test_size must be positive")
    step_size = step_size or test_size
    splits = []
    start = 0
    while start + train_size + test_size <= len(dates):
        train = dates[start : start + train_size]
        test = dates[start + train_size : start + train_size + test_size]
        splits.append((train, test))
        start += step_size
    return splits
