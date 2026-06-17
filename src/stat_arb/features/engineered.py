import pandas as pd


def rolling_zscore(values: pd.DataFrame, window: int) -> pd.DataFrame:
    mean = values.rolling(window).mean()
    std = values.rolling(window).std()
    return (values - mean) / std.replace(0, pd.NA)


def cross_sectional_zscore(values: pd.DataFrame) -> pd.DataFrame:
    row_mean = values.mean(axis=1)
    row_std = values.std(axis=1).replace(0, pd.NA)
    return values.sub(row_mean, axis=0).div(row_std, axis=0)
