from __future__ import annotations

from stat_arb.backtest.engine import BacktestResult, run_backtest
from stat_arb.config import DEFAULT_UNIVERSE, StrategyConfig
from stat_arb.data.loader import load_real_data
from stat_arb.features.pipeline import build_feature_set
from stat_arb.portfolio.constructor import build_dollar_neutral_portfolio


def run_baseline_research(
    config: StrategyConfig | None = None,
    symbols: list[str] | None = None,
    refresh: bool = False,
) -> tuple[dict[str, object], BacktestResult]:
    config = config or StrategyConfig()
    symbols = symbols or DEFAULT_UNIVERSE
    prices, factors = load_real_data(symbols=symbols, start=config.start, refresh=refresh)
    features = build_feature_set(prices, factors, signal_lookback=config.lookback)
    weights = build_dollar_neutral_portfolio(
        features["signal"],
        top_n=config.top_n,
        gross_leverage=config.gross_leverage,
    )
    result = run_backtest(
        features["returns"],
        weights,
        rebalance_frequency=config.rebalance_frequency,
        transaction_cost_bps=config.transaction_cost_bps,
        slippage_bps=config.slippage_bps,
        annualization=config.annualization,
    )
    return features, result
