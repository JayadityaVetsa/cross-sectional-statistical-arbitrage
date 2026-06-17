from stat_arb.config import StrategyConfig
from stat_arb.research import run_baseline_research


def test_baseline_pipeline_runs_end_to_end_and_costs_reduce_returns():
    _, low_cost = run_baseline_research(StrategyConfig(transaction_cost_bps=0, slippage_bps=0))
    _, high_cost = run_baseline_research(StrategyConfig(transaction_cost_bps=20, slippage_bps=10))

    assert len(low_cost.equity_curve) > 200
    assert set(low_cost.metrics) >= {"total_return", "sharpe", "max_drawdown", "total_cost"}
    assert high_cost.metrics["total_cost"] > low_cost.metrics["total_cost"]
    assert high_cost.portfolio_returns.sum() < low_cost.portfolio_returns.sum()
