from __future__ import annotations

from stat_arb.config import DEFAULT_UNIVERSE
from stat_arb.data.loader import load_real_data


def generate_sample_data(
    symbols: list[str] | None = None,
    start: str = "2020-01-01",
    periods: int | None = None,
    seed: int | None = None,
):
    """Compatibility wrapper retained for older entry points.

    This project now uses real market data only. The function returns cached or
    freshly downloaded real data instead of synthetic samples.
    """

    del periods, seed
    return load_real_data(symbols=symbols or DEFAULT_UNIVERSE, start=start)
