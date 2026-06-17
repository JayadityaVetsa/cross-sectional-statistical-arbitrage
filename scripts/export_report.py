from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    metrics_path = Path("data/processed/baseline_metrics.json")
    if not metrics_path.exists():
        raise SystemExit("Run scripts/run_backtest.py before exporting a report.")
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    lines = ["# Baseline Backtest Report", ""]
    lines.extend(f"- {key}: {value:.4f}" for key, value in metrics.items())
    Path("data/processed/baseline_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote data/processed/baseline_report.md")


if __name__ == "__main__":
    main()
