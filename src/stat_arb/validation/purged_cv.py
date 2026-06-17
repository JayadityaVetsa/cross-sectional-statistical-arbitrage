from __future__ import annotations

import numpy as np
import pandas as pd


def purged_kfold_indices(
    dates: pd.DatetimeIndex,
    n_splits: int = 5,
    embargo: int = 5,
) -> list[tuple[np.ndarray, np.ndarray]]:
    if n_splits < 2:
        raise ValueError("n_splits must be at least 2")
    indices = np.arange(len(dates))
    folds = np.array_split(indices, n_splits)
    splits = []
    for test in folds:
        lo = max(test[0] - embargo, 0)
        hi = min(test[-1] + embargo + 1, len(dates))
        purged = set(indices[lo:hi])
        train = np.array([idx for idx in indices if idx not in purged])
        splits.append((train, test))
    return splits
