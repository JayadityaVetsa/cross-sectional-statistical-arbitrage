import pandas as pd

from stat_arb.validation.purged_cv import purged_kfold_indices
from stat_arb.validation.walk_forward import walk_forward_splits


def test_walk_forward_splits_are_time_ordered():
    dates = pd.bdate_range("2024-01-01", periods=30)
    splits = walk_forward_splits(dates, train_size=10, test_size=5)

    assert len(splits) == 4
    train, test = splits[0]
    assert train.max() < test.min()


def test_purged_kfold_applies_embargo():
    dates = pd.bdate_range("2024-01-01", periods=20)
    splits = purged_kfold_indices(dates, n_splits=4, embargo=2)

    train, test = splits[1]
    assert not set(train).intersection(set(range(test[0] - 2, test[-1] + 3)))
