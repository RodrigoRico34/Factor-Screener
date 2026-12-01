from sqlalchemy.orm import Session
import pandas as pd
from app.core.factors import build_monthly_prices
from app.core.factors import compute_momentum
import numpy as np


def run_backtest_core(db: Session) -> pd.Series:
    """
    Simulate the monthly long decile 10 / short decile 1 momentum strategy.

    Deciles are computed each month from the 12-month momentum, then applied to the
    returns of the following month (no look-ahead). Positions are equal-weighted.
    Returns a Series: month-end date -> strategy return for the next month.
    Raises ValueError if there are no prices in the database.
    """
    monthly = build_monthly_prices(db)

    if monthly.empty:
        raise ValueError("No prices in the database, run the seed first")

    returns = monthly.pct_change(fill_method=None)

    momentum = compute_momentum(monthly, 12)

    # Rank stocks each month by momentum (0 to 1), then convert to deciles (1 = worst, 10 = best)
    ranked_momentum = momentum.rank(axis=1, pct=True)
    deciles = np.ceil(ranked_momentum * 10)

    # Deciles at month t are used to invest during month t+1, so we shift returns back by one row
    future_returns = returns.shift(-1)

    long_ret = future_returns.where(deciles == 10).mean(axis=1)
    short_ret = future_returns.where(deciles == 1).mean(axis=1)
    strategy_ret = long_ret - short_ret

    return strategy_ret.dropna()