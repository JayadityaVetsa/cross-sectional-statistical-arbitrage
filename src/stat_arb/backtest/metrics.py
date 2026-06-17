from __future__ import annotations

import numpy as np
import pandas as pd


def compute_equity_curve(returns: pd.Series) -> pd.Series:
    return (1 + returns.fillna(0.0)).cumprod()


def compute_drawdown(equity_curve: pd.Series) -> pd.Series:
    return equity_curve / equity_curve.cummax() - 1


def compute_sharpe_ratio(returns: pd.Series, annualization: int = 252) -> float:
    clean = returns.dropna()
    if clean.std() == 0 or clean.empty:
        return 0.0
    return float(clean.mean() / clean.std() * np.sqrt(annualization))


def summarize_returns(returns: pd.Series, costs: pd.Series, turnover: pd.Series, annualization: int = 252) -> dict[str, float]:
    equity = compute_equity_curve(returns)
    drawdown = compute_drawdown(equity)
    years = max(len(returns) / annualization, 1 / annualization)
    total_return = float(equity.iloc[-1] - 1) if len(equity) else 0.0
    annualized_return = float(equity.iloc[-1] ** (1 / years) - 1) if len(equity) else 0.0
    return {
        "total_return": total_return,
        "annualized_return": annualized_return,
        "annualized_volatility": float(returns.std() * np.sqrt(annualization)),
        "sharpe": compute_sharpe_ratio(returns, annualization),
        "max_drawdown": float(drawdown.min()) if len(drawdown) else 0.0,
        "hit_rate": float((returns > 0).mean()) if len(returns) else 0.0,
        "average_turnover": float(turnover.mean()) if len(turnover) else 0.0,
        "total_cost": float(costs.sum()) if len(costs) else 0.0,
    }
