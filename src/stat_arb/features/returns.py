import numpy as np
import pandas as pd


def compute_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.pct_change(fill_method=None)


def compute_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return np.log(prices).diff()
