from __future__ import annotations

from pathlib import Path

import pandas as pd
import yfinance as yf

from stat_arb.config import DEFAULT_BENCHMARK, DEFAULT_UNIVERSE
from stat_arb.data.schema import validate_factor_frame, validate_price_frame

ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
PRICE_CACHE = RAW_DIR / "real_prices.csv"
FACTOR_CACHE = RAW_DIR / "real_factors.csv"


def _ensure_cache_dirs() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def _normalize_download(frame: pd.DataFrame, ticker: str) -> pd.DataFrame:
    if frame.empty:
        raise ValueError(f"No rows returned for {ticker}")

    frame = frame.copy().reset_index()
    cleaned_columns: list[str] = []
    for col in frame.columns:
        if isinstance(col, tuple):
            flat = [part for part in col if part and part != ticker]
            col = flat[-1] if flat else col[-1]
        cleaned_columns.append(str(col))
    frame.columns = cleaned_columns
    rename_map = {col: col.lower().replace(" ", "_") for col in frame.columns}
    frame = frame.rename(columns=rename_map)
    if "adj_close" not in frame.columns and "close" in frame.columns:
        frame["adj_close"] = frame["close"]
    frame["ticker"] = ticker
    expected = ["date", "ticker", "open", "high", "low", "close", "adj_close", "volume"]
    frame = frame[[col for col in expected if col in frame.columns]]
    if "date" not in frame.columns:
        raise ValueError(f"Ticker download for {ticker} did not include dates")
    for col in ["open", "high", "low", "close", "adj_close", "volume"]:
        if col not in frame.columns:
            frame[col] = pd.NA
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.dropna(subset=["adj_close"])
    frame["volume"] = frame["volume"].fillna(0).astype("int64")
    return frame[expected]


def _download_ticker(ticker: str, start: str, end: str | None = None) -> pd.DataFrame:
    raw = yf.download(
        ticker,
        start=start,
        end=end,
        auto_adjust=False,
        progress=False,
        threads=False,
    )
    return _normalize_download(raw, ticker)


def _build_factor_frame(benchmark_prices: pd.DataFrame) -> pd.DataFrame:
    bench = benchmark_prices.sort_values("date").set_index("date")
    close = bench["adj_close"].astype(float)
    daily = close.pct_change()
    factor_frame = pd.DataFrame(
        {
            "date": close.index,
            "market": daily,
            "market_5d": close.pct_change(5),
            "market_20d": close.pct_change(20),
            "market_vol20": daily.rolling(20).std() * (252 ** 0.5),
        }
    ).dropna().reset_index(drop=True)
    return factor_frame


def download_real_market_data(
    symbols: list[str] | None = None,
    benchmark: str = DEFAULT_BENCHMARK,
    start: str = "2020-01-01",
    end: str | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    _ensure_cache_dirs()
    symbols = symbols or DEFAULT_UNIVERSE
    price_frames = [_download_ticker(symbol, start=start, end=end) for symbol in symbols]
    prices = pd.concat(price_frames, ignore_index=True).sort_values(["date", "ticker"]).reset_index(drop=True)
    benchmark_prices = _download_ticker(benchmark, start=start, end=end)
    factors = _build_factor_frame(benchmark_prices)
    validate_price_frame(prices)
    validate_factor_frame(factors)
    prices.to_csv(PRICE_CACHE, index=False)
    factors.to_csv(FACTOR_CACHE, index=False)
    return prices, factors


def _read_cache(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(path)
    return pd.read_csv(path, parse_dates=["date"])


def load_real_data(
    symbols: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    refresh: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    _ensure_cache_dirs()
    if refresh or not (PRICE_CACHE.exists() and FACTOR_CACHE.exists()):
        prices, factors = download_real_market_data(symbols=symbols, start=start or "2020-01-01", end=end)
    else:
        prices = _read_cache(PRICE_CACHE)
        factors = _read_cache(FACTOR_CACHE)
        if symbols:
            cached_symbols = set(prices["ticker"].dropna().unique())
            requested_symbols = set(symbols)
            if not requested_symbols.issubset(cached_symbols):
                prices, factors = download_real_market_data(
                    symbols=symbols,
                    start=start or "2020-01-01",
                    end=end,
                )

    if symbols:
        prices = prices[prices["ticker"].isin(symbols)].copy()
    if start:
        start_ts = pd.Timestamp(start)
        prices = prices[prices["date"] >= start_ts].copy()
        factors = factors[factors["date"] >= start_ts].copy()
    if end:
        end_ts = pd.Timestamp(end)
        prices = prices[prices["date"] <= end_ts].copy()
        factors = factors[factors["date"] <= end_ts].copy()

    prices = prices.sort_values(["date", "ticker"]).reset_index(drop=True)
    factors = factors.sort_values("date").reset_index(drop=True)
    validate_price_frame(prices)
    validate_factor_frame(factors)
    return prices, factors


def load_price_data(
    source: str | Path = PRICE_CACHE,
    symbols: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
) -> pd.DataFrame:
    if str(source) == "real":
        prices, _ = load_real_data(symbols=symbols, start=start, end=end)
        return prices
    prices = pd.read_csv(Path(source), parse_dates=["date"])
    if symbols:
        prices = prices[prices["ticker"].isin(symbols)].copy()
    if start:
        prices = prices[prices["date"] >= pd.Timestamp(start)].copy()
    if end:
        prices = prices[prices["date"] <= pd.Timestamp(end)].copy()
    prices = prices.sort_values(["date", "ticker"]).reset_index(drop=True)
    validate_price_frame(prices)
    return prices


def load_factor_data(
    source: str | Path = FACTOR_CACHE,
    start: str | None = None,
    end: str | None = None,
) -> pd.DataFrame:
    if str(source) == "real":
        _, factors = load_real_data(start=start, end=end)
        return factors
    factors = pd.read_csv(Path(source), parse_dates=["date"])
    if start:
        factors = factors[factors["date"] >= pd.Timestamp(start)].copy()
    if end:
        factors = factors[factors["date"] <= pd.Timestamp(end)].copy()
    factors = factors.sort_values("date").reset_index(drop=True)
    validate_factor_frame(factors)
    return factors


def load_market_data(symbols: list[str] | None = None, start: str | None = None, end: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    return load_real_data(symbols=symbols, start=start, end=end)


def load_sample_data(symbols: list[str] | None = None, start: str | None = None, end: str | None = None):
    """Backward-compatible alias for the old API. Returns real cached market data."""

    return load_real_data(symbols=symbols, start=start, end=end)
