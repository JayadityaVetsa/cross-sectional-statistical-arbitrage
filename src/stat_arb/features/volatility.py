import numpy as np
import pandas as pd


def rolling_volatility(returns: pd.DataFrame, window: int = 20, annualization: int = 252) -> pd.DataFrame:
    return returns.rolling(window).std() * np.sqrt(annualization)


def rolling_sharpe(returns: pd.DataFrame, rf: float = 0.0, window: int = 63, annualization: int = 252) -> pd.DataFrame:
    excess = returns - rf / annualization
    vol = excess.rolling(window).std()
    return excess.rolling(window).mean().div(vol).mul(np.sqrt(annualization))
