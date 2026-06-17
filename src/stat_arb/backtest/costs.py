import pandas as pd


def estimate_transaction_costs(trades: pd.DataFrame | pd.Series, bps: float) -> pd.Series | float:
    return trades.abs().sum(axis=1) * bps / 10_000 if isinstance(trades, pd.DataFrame) else float(trades.abs().sum() * bps / 10_000)


def estimate_slippage(trades: pd.DataFrame | pd.Series, bps: float) -> pd.Series | float:
    return estimate_transaction_costs(trades, bps)
