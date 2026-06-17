# Research Background

## Primary Implementation Reference

Marco Avellaneda and Jeong-Hyun Lee, **"Statistical Arbitrage in the U.S. Equities Market,"** *Quantitative Finance*, 2010.

- DOI: https://doi.org/10.1080/14697680903124632

This paper is the closest academic reference for the implemented baseline. It studies market-neutral statistical arbitrage by removing common factor movements, modeling the remaining stock-specific residuals, and trading their tendency to mean revert.

The project follows the same broad sequence:

1. estimate stock returns relative to common market factors;
2. compute residual returns;
3. standardize residual behavior;
4. rank stocks cross-sectionally;
5. form a long-short portfolio;
6. evaluate net performance after trading costs.

The implementation is intentionally simpler than the paper. It uses SPY-derived factors rather than a large principal-component or ETF factor model, and it uses rank-based portfolio weights rather than an Ornstein-Uhlenbeck calibration.

## Machine-Learning Extension Reference

Shihao Gu, Bryan Kelly, and Dacheng Xiu, **"Empirical Asset Pricing via Machine Learning,"** *The Review of Financial Studies*, 2020.

- DOI: https://doi.org/10.1093/rfs/hhaa009

This paper motivates the repository's future machine-learning layer. It treats expected-return estimation as a high-dimensional prediction problem and emphasizes time-ordered out-of-sample evaluation, regularization, and economically meaningful portfolio tests.

The current Streamlit strategy is the residual mean-reversion baseline. It does not yet reproduce the paper's large characteristic dataset or nonlinear model comparison.

## Backtest-Reliability References

- David H. Bailey, Jonathan M. Borwein, Marcos Lopez de Prado, and Qiji Jim Zhu, **"The Probability of Backtest Overfitting,"** *The Journal of Computational Finance*, 2016. https://doi.org/10.21314/JCF.2016.322
- David H. Bailey and Marcos Lopez de Prado, **"The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality,"** 2014. https://doi.org/10.2139/ssrn.2460551
- Stephen Boyd et al., **"Multi-Period Trading via Convex Optimization,"** 2017. https://arxiv.org/abs/1705.00109

These references motivate purged validation, honest reporting after costs, skepticism toward parameter searches, and turnover-aware portfolio construction.

## Core Equations

For stock \(i\) on date \(t\), the baseline estimates:

```text
stock return = common-factor component + residual return
```

The residual is standardized using recent history:

```text
z-score = (current residual - rolling residual mean) / rolling residual volatility
```

The strategy uses a contrarian score:

```text
signal = -z-score
```

Stocks with the highest scores become long candidates and stocks with the lowest scores become short candidates. The portfolio assigns equal gross exposure to both sides.

## Interpretation

A positive signal does not mean a company is fundamentally undervalued. It means the stock recently moved unusually weakly relative to the selected comparison group and market-factor estimate. The strategy expects some of that relative move to reverse.

This distinction is important: the model is a short-horizon relative-value model, not a discounted-cash-flow valuation model and not a general stock recommendation engine.

## Known Limitations

- Mean reversion is regime-dependent and can fail during persistent trends.
- Small universes produce unstable ranks.
- Current-constituent universes introduce survivorship and selection bias.
- Repeatedly testing universes and settings creates backtest overfitting risk.
- Transaction costs are simplified, and borrow fees are omitted.
- Market-factor residualization does not guarantee sector or style neutrality.
- Historical Sharpe ratios are estimates with substantial uncertainty.
