# Cross-Sectional Statistical Arbitrage

A Python research project for testing a market-neutral residual mean-reversion strategy on groups of liquid U.S. stocks. It includes data ingestion, feature engineering, portfolio construction, transaction-cost-aware backtesting, validation utilities, tests, and a Streamlit dashboard.

This repository is intended for research and education. Its signals are not personalized investment advice.

## Strategy

The baseline strategy:

1. downloads adjusted daily prices from Yahoo Finance;
2. estimates each stock's return relative to SPY-derived market factors;
3. measures whether the residual return is unusually high or low;
4. ranks stocks within the selected universe;
5. buys the highest mean-reversion scores and shorts the lowest;
6. holds a dollar-neutral portfolio and deducts transaction costs and slippage.

The model compares stocks with one another. A universe of related companies is generally more meaningful than a single ticker or a mixture of unrelated industries.

## Example Universe

The default research example is a liquid U.S. consumer-staples basket:

```text
KO, PEP, PG, CL, KMB, GIS, KHC, MDLZ
```

Using a 60-trading-day signal, two positions per side, monthly rebalancing, 5 basis points of transaction costs, and 2 basis points of slippage, the cached June 2026 research run produced:

| Period | Net return | Sharpe | Maximum drawdown |
| --- | ---: | ---: | ---: |
| 2020-2022 | 13.0% | 0.71 | -6.9% |
| 2023-latest data | 31.6% | 1.16 | -7.4% |
| Full period | 48.7% | 0.97 | -7.4% |

These figures are historical simulations, not forecasts. The universe and settings were compared with alternatives, so selection bias remains a material limitation.

## Installation

Python 3.11 or newer and [uv](https://docs.astral.sh/uv/) are recommended.

```bash
uv sync --extra dev
uv run python scripts/prepare_data.py
uv run pytest
uv run streamlit run app/streamlit_app.py
```

Open `http://localhost:8501` unless Streamlit reports a different port.

## Dashboard

The Streamlit app provides:

- preset and custom stock universes;
- plain-language signal explanations;
- ticker-level signal history;
- ranked long and short candidates;
- net equity, drawdown, turnover, and cost charts;
- metric help icons and a beginner glossary;
- links to the academic research behind the implementation.

## Reproduce Universe Comparisons

```bash
uv run python scripts/benchmark_universes.py
```

The script compares several economically related stock groups using slower monthly rebalancing. Data downloads are cached under `data/raw/` and are excluded from Git.

## Project Structure

```text
app/                 Streamlit dashboard
scripts/             Data preparation and benchmark commands
src/stat_arb/        Research and backtesting package
tests/               Unit and integration tests
data/raw/            Local market-data cache, excluded from Git
data/processed/      Generated research outputs, excluded from Git
```

# Detailed Explanation of the Framework

This repository implements a cross-sectional statistical arbitrage (stat-arb) backtesting engine based on the landmark 2010 paper, [*"Statistical arbitrage in the US equities market"*](https://www.tandfonline.com/doi/abs/10.1080/14697680903124632) by Marco Avellaneda and Jeong-Hyun Lee [1.2.1]. 

## Core Philosophy: Generalized Pairs Trading

Traditional pairs trading involves taking two highly correlated assets (e.g., Stock A and Stock B), waiting for their price spread to widen, and betting that they will eventually converge. 

This framework generalizes that concept to a multi-asset universe [1.2.2]. Instead of trading Stock A against Stock B, **we trade Stock A against its systematic market and industry sector drivers** [1.2.2, 5.3.8]. By stripping away all broad market movements (beta), we isolate the pure, stock-specific (idiosyncratic) price movement [1.2.2]. This isolated price spread is highly mean-reverting and forms the basis of our trading signal [3.4.3].

---

## The Execution Pipeline

The algorithm operates in six mathematical and logical stages:

### 1. Systematic Factor Neutralization (De-factoring)
A stock's return $R_i(t)$ is driven by systematic market/sector factors and asset-specific news [1.2.2]. To isolate the asset-specific component, we regress the stock's daily returns against broad market drivers [3.4.5]:

$$R_i(t) = \beta_{i,0} + \sum_{j=1}^{F} \beta_{i,j} F_j(t) + \epsilon_i(t)$$

Where:
* $R_i(t)$ is the daily return of stock $i$ at time $t$.
* $F_j(t)$ is the daily return of systematic factor $j$ [3.4.3]. This can be represented by:
  * **Sector ETFs** (e.g., XLK, XLF, XLE) [1.2.2].
  * **Principal Components (PCA)** extracted directly from the empirical correlation matrix of the stock universe [1.2.2, 1.2.3, 1.2.8].
* $\beta_{i,j}$ represents the stock's exposure (beta) to those systematic factors.
* $\epsilon_i(t)$ is the **residual (idiosyncratic) return**—the price movement unique to the stock after removing all sector and market moves [1.2.2].

---

### 2. Building the Cumulative Residual Spread
Because daily residual returns $\epsilon_i(t)$ are noisy, we construct a synthetic asset price called the **cumulative residual spread** $X_i(t)$ [5.3.7]:

$$X_i(t) = \sum_{s=1}^t \epsilon_i(s)$$

This spread behaves like a stock price curve that has been completely neutralized against market swings [1.2.2, 1.2.3, 1.2.8].

---

### 3. Modeling via the Ornstein-Uhlenbeck (OU) Process
Since $X_i(t)$ has no systematic risk, it is expected to be stationary and mean-reverting [1.2.2]. We model its dynamics using a continuous-time **Ornstein-Uhlenbeck (OU) process** [3.4.3]:

$$dX_i(t) = \kappa_i (\theta_i - X_i(t)) dt + \sigma_i dW_i(t)$$

Where:
* $\kappa_i$ is the **speed of mean reversion** (how quickly the spread snaps back to its historical average) [5.3.7].
* $\theta_i$ is the **long-term equilibrium mean** of the spread.
* $\sigma_i$ is the **volatility** of the residual process.
* $dW_i(t)$ represents standard Brownian motion.

---

### 4. Parameter Estimation
To estimate the continuous-time OU parameters using daily discrete data, we fit $X_i(t)$ to an **AR(1) time-series model** over a rolling window (e.g., 60 or 250 days):

$$X_i(t) = a_i + b_i X_i(t-1) + \zeta_i(t)$$

From the regression coefficients ($a_i$, $b_i$, and the variance of the residuals $\text{Var}(\zeta_i)$), we extract the OU parameters [3.4.3, 5.3.7]:

* $\kappa_i = -\frac{\ln(b_i)}{\Delta t}$ (assuming daily time step $\Delta t = 1$)
* $\theta_i = \frac{a_i}{1 - b_i}$
* $\sigma_{eq, i} = \sqrt{\frac{\text{Var}(\zeta_i)}{1 - b_i^2}}$ (where $\sigma_{eq, i}$ is the steady-state/equilibrium standard deviation)

---

### 5. Generating the S-Score Trading Signal
The key metric used to evaluate mispricing is the **s-score** ($s_i$) [3.4.3]:

$$s_i = \frac{X_i(t) - m_i}{\sigma_{eq, i}}$$

Where $m_i$ represents the long-term mean of the process adjusted for short-term bias. 

The **s-score** measures exactly how many standard deviations the stock's idiosyncratic price is away from its factor-predicted fair value [3.4.3]. 
* A highly positive s-score implies the stock is temporarily overvalued compared to its sector/market peers [3.4.3].
* A highly negative s-score implies the stock is temporarily undervalued [3.4.3].

---

### 6. Trading and Hedging Rules
The model generates trades when the s-score crosses predefined entry and exit thresholds [3.4.5]:

| Signal | S-Score Condition | Action |
| :--- | :--- | :--- |
| **Open Long** | $s_i < -1.25$ | Buy stock $i$, Sell $\beta_{i,j}$ dollars of Factor $j$ |
| **Open Short** | $s_i > +1.25$ | Short stock $i$, Buy $\beta_{i,j}$ dollars of Factor $j$ |
| **Close Long** | $s_i \ge -0.50$ | Exit long stock and close the factor short |
| **Close Short** | $s_i \le +0.50$ | Exit short stock and close the factor long |

**Why do we trade the factors?** 
If we only buy the cheap stock, we remain exposed to market risk. To stay market-neutral, every long position in stock $i$ is hedged by shorting its corresponding beta-weighted factor exposure ($\beta_{i,j}$ of Factor $j$) [1.2.3, 1.2.8]. This guarantees that the overall trade is insulated from market-wide crashes or sector rallies [1.2.3, 1.2.8].

---

## System Architecture

The codebase is organized into modular components to replicate this lifecycle:

1. **Data Pipeline:** Ingests historical daily OHLCV price data for the target stock universe and benchmark indices/sector ETFs, handling data alignment, corporate actions, and missing entries.
2. **Factor Module:** Implements OLS/Ridge regressions and Principal Component Analysis (PCA) to extract systematic exposures and compute residual returns [3.4.5].
3. **Estimation Engine:** Solves the AR(1)/OU equations on a rolling basis to generate daily parameters ($\kappa$, $\theta$, $\sigma_{eq}$) [3.4.3].
4. **Signal & Backtesting Engine:** Simulates historical execution [1.2.3, 5.3.4]. It tracks open long/short positions, calculates transaction costs, executes factor hedges, and generates performance metrics like the Sharpe Ratio and maximum drawdown.

---

## Practical Challenges & Limitations

While this model is mathematically elegant, implementing it in live trading comes with critical structural challenges:
* **Transaction Costs & Slippage:** Because the strategy trades a large basket of stocks and frequently rebalances, transaction fees and borrow costs (especially for hard-to-borrow shorts) can eat away a significant portion of the alpha [1.2.3, 5.3.3].
* **Regime Shifts:** If a stock's underlying business model fundamentally changes, its price divergence might not be a temporary anomaly, but a structural shift. The model may continue buying a "cheap" stock that is actually in a permanent decline.
* **Execution Latency:** Mean-reversion windows can be brief, meaning delay in execution can result in missing the optimal entry and exit windows.

See [RESEARCH.md](RESEARCH.md) for academic references and [ARCHITECTURE.md](ARCHITECTURE.md) for implementation details.
