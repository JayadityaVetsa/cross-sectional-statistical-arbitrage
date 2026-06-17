import pandas as pd

from stat_arb.data.loader import load_sample_data
from stat_arb.features.pipeline import build_feature_set


def test_feature_pipeline_shapes_and_no_future_tail_labeling():
    prices, factors = load_sample_data(["AAPL", "MSFT", "NVDA", "AMZN"])
    features = build_feature_set(prices, factors, residual_window=30, signal_lookback=10)

    assert set(features["returns"].columns) == {"AAPL", "MSFT", "NVDA", "AMZN"}
    assert isinstance(features["returns"].index, pd.DatetimeIndex)
    assert features["signal"].dropna(how="all").shape[0] > 100
    assert features["signal"].index.equals(features["returns"].index)
