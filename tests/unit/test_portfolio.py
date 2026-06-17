import pandas as pd

from stat_arb.portfolio.constructor import build_dollar_neutral_portfolio


def test_dollar_neutral_portfolio_balances_long_and_short_books():
    scores = pd.DataFrame(
        [[2.0, 1.0, -1.0, -2.0]],
        index=pd.to_datetime(["2024-01-02"]),
        columns=["A", "B", "C", "D"],
    )
    weights = build_dollar_neutral_portfolio(scores, top_n=1, gross_leverage=1.0)

    assert weights.iloc[0].sum() == 0
    assert weights.iloc[0].abs().sum() == 1.0
    assert weights.loc[scores.index[0], "A"] == 0.5
    assert weights.loc[scores.index[0], "D"] == -0.5
