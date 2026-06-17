from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from stat_arb.config import StrategyConfig  # noqa: E402
from stat_arb.data.loader import load_real_data  # noqa: E402
from stat_arb.research import run_baseline_research  # noqa: E402


UNIVERSES = {
    "Large U.S. banks": ["JPM", "BAC", "C", "WFC", "GS", "MS", "PNC", "USB"],
    "Oil and energy": ["XOM", "CVX", "COP", "EOG", "OXY", "SLB", "MPC", "PSX"],
    "Consumer staples": ["KO", "PEP", "PG", "CL", "KMB", "GIS", "KHC", "MDLZ"],
    "Semiconductors": ["NVDA", "AMD", "AVGO", "QCOM", "TXN", "ADI", "MU", "INTC"],
    "Mega-cap technology": ["AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "NFLX", "TSLA"],
}


def main() -> None:
    all_symbols = sorted({symbol for symbols in UNIVERSES.values() for symbol in symbols})
    load_real_data(symbols=all_symbols, start="2020-01-01")

    settings = [
        ("20-day, monthly", 20, "ME"),
        ("60-day, monthly", 60, "ME"),
    ]
    rows = []
    for name, symbols in UNIVERSES.items():
        for setting, lookback, frequency in settings:
            config = StrategyConfig(
                start="2020-01-01",
                lookback=lookback,
                top_n=2,
                rebalance_frequency=frequency,
                transaction_cost_bps=5.0,
                slippage_bps=2.0,
            )
            _, result = run_baseline_research(config, symbols=symbols)
            rows.append(
                {
                    "universe": name,
                    "setting": setting,
                    "tickers": ", ".join(symbols),
                    **result.metrics,
                }
            )

    columns = [
        "universe",
        "setting",
        "tickers",
        "total_return",
        "annualized_return",
        "annualized_volatility",
        "sharpe",
        "max_drawdown",
        "average_turnover",
        "total_cost",
    ]
    results = pd.DataFrame(rows)[columns].sort_values("sharpe", ascending=False)
    print(results.to_string(index=False, float_format=lambda value: f"{value:.4f}"))


if __name__ == "__main__":
    main()
