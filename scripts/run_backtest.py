from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from stat_arb.config import StrategyConfig  # noqa: E402
from stat_arb.research import run_baseline_research  # noqa: E402


def main() -> None:
    features, result = run_baseline_research(StrategyConfig())
    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"equity": result.equity_curve, "drawdown": result.drawdown}).to_csv(output_dir / "baseline_equity.csv")
    latest_date = features["signal"].index[-1]
    features["signal"].tail(1).T.rename(columns={latest_date: "score"}).to_csv(output_dir / "latest_signals.csv")
    (output_dir / "baseline_metrics.json").write_text(json.dumps(result.metrics, indent=2), encoding="utf-8")
    print(json.dumps(result.metrics, indent=2))


if __name__ == "__main__":
    main()
