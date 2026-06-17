from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from stat_arb.config import DEFAULT_UNIVERSE, StrategyConfig  # noqa: E402
from stat_arb.data.loader import load_real_data  # noqa: E402
from stat_arb.features.pipeline import build_feature_set  # noqa: E402
from stat_arb.portfolio.constructor import build_dollar_neutral_portfolio  # noqa: E402
from stat_arb.backtest.engine import run_backtest  # noqa: E402


def main() -> None:
    prices, factors = load_real_data(symbols=DEFAULT_UNIVERSE, start=StrategyConfig().start, refresh=True)
    features = build_feature_set(prices, factors, signal_lookback=StrategyConfig().lookback)
    weights = build_dollar_neutral_portfolio(features["signal"], top_n=StrategyConfig().top_n)
    result = run_backtest(features["returns"], weights)

    output = Path("data/processed")
    output.mkdir(parents=True, exist_ok=True)
    prices.to_csv(Path("data/raw/real_prices.csv"), index=False)
    factors.to_csv(Path("data/raw/real_factors.csv"), index=False)
    result.equity_curve.rename("equity").to_frame().assign(drawdown=result.drawdown).to_csv(output / "baseline_equity.csv")
    features["signal"].tail(1).T.rename(columns={features["signal"].index[-1]: "score"}).to_csv(output / "latest_signals.csv")
    (output / "baseline_metrics.json").write_text(json.dumps(result.metrics, indent=2), encoding="utf-8")
    print(json.dumps(result.metrics, indent=2))


if __name__ == "__main__":
    main()
