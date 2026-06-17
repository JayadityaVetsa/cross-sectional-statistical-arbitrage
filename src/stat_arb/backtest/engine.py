from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from stat_arb.backtest.costs import estimate_slippage, estimate_transaction_costs
from stat_arb.backtest.metrics import compute_drawdown, compute_equity_curve, summarize_returns
from stat_arb.portfolio.rebalance import should_rebalance


@dataclass
class BacktestResult:
    portfolio_returns: pd.Series
    gross_returns: pd.Series
    costs: pd.Series
    turnover: pd.Series
    weights: pd.DataFrame
    equity_curve: pd.Series
    drawdown: pd.Series
    metrics: dict[str, float]


def run_backtest(
    returns: pd.DataFrame,
    target_weights: pd.DataFrame,
    rebalance_frequency: str = "W-FRI",
    transaction_cost_bps: float = 5.0,
    slippage_bps: float = 2.0,
    annualization: int = 252,
) -> BacktestResult:
    returns, target_weights = returns.align(target_weights, join="inner", axis=0)
    target_weights = target_weights.reindex(columns=returns.columns).fillna(0.0)

    rebalance_days = should_rebalance(returns.index, rebalance_frequency)
    live_weights = pd.DataFrame(0.0, index=returns.index, columns=returns.columns)
    costs = pd.Series(0.0, index=returns.index)
    turnover = pd.Series(0.0, index=returns.index)
    current = pd.Series(0.0, index=returns.columns)

    for date in returns.index:
        if bool(rebalance_days.loc[date]):
            target = target_weights.loc[date].fillna(0.0)
            trade = target - current
            turnover.loc[date] = trade.abs().sum()
            costs.loc[date] = estimate_transaction_costs(trade, transaction_cost_bps) + estimate_slippage(trade, slippage_bps)
            current = target
        live_weights.loc[date] = current
        current = current * (1 + returns.loc[date].fillna(0.0))
        gross = current.abs().sum()
        if gross > 0:
            current = current / gross * live_weights.loc[date].abs().sum()
        live_weights.loc[date] = current

    gross_returns = (live_weights.shift(1).fillna(0.0) * returns.fillna(0.0)).sum(axis=1)
    net_returns = gross_returns - costs
    equity = compute_equity_curve(net_returns)
    drawdown = compute_drawdown(equity)
    metrics = summarize_returns(net_returns, costs, turnover, annualization)
    return BacktestResult(net_returns, gross_returns, costs, turnover, live_weights, equity, drawdown, metrics)
