from dataclasses import dataclass

DEFAULT_UNIVERSE = ["AAPL", "MSFT", "NVDA", "AMZN", "META", "TSLA", "JPM", "XOM"]
DEFAULT_BENCHMARK = "SPY"
DEFAULT_CACHE_DAYS = 5 * 252


@dataclass(frozen=True)
class StrategyConfig:
    lookback: int = 20
    top_n: int = 2
    gross_leverage: float = 1.0
    rebalance_frequency: str = "W-FRI"
    transaction_cost_bps: float = 5.0
    slippage_bps: float = 2.0
    annualization: int = 252
    start: str = "2020-01-01"
