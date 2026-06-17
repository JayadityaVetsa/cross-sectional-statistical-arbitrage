import pandas as pd


def compute_trades(current: pd.Series, target: pd.Series) -> pd.Series:
    aligned_current, aligned_target = current.align(target, fill_value=0.0)
    return aligned_target - aligned_current


def should_rebalance(dates: pd.DatetimeIndex, frequency: str = "W-FRI") -> pd.Series:
    marker = pd.Series(False, index=dates)
    normalized_frequency = frequency.upper()
    if normalized_frequency in {"D", "DAILY"}:
        marker[:] = True
        return marker
    if normalized_frequency in {"M", "MONTHLY"}:
        normalized_frequency = "ME"
    period_ends = pd.Series(1, index=dates).resample(normalized_frequency).last().index
    marker.loc[marker.index.intersection(period_ends)] = True
    marker.iloc[0] = True
    return marker
