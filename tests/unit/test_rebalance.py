import pandas as pd

from stat_arb.portfolio.rebalance import should_rebalance


def test_monthly_rebalance_alias_uses_supported_pandas_frequency():
    dates = pd.bdate_range("2024-01-01", periods=60)

    marker = should_rebalance(dates, "M")

    assert marker.iloc[0]
    assert marker.sum() >= 2


def test_month_end_rebalance_frequency_is_supported():
    dates = pd.bdate_range("2024-01-01", periods=60)

    marker = should_rebalance(dates, "ME")

    assert marker.iloc[0]
    assert marker.sum() >= 2
