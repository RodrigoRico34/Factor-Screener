from sqlalchemy.orm import Session
import pandas as pd
from app.core.factors import build_monthly_prices
from app.core.factors import compute_momentum
import numpy as np


# This function was partly written with the help of Claude
def calculate_annualized_return(monthly_returns: pd.Series) -> float:
    n = len(monthly_returns)

    if n == 0:
        raise ValueError("No monthly returns available")

    # Multiply all monthly growth factors to obtain the cumulative growth factor
    # Example: (1 + 0.02) * (1 + 0.03) * (1 - 0.01)
    cumulative_return = (1 + monthly_returns).prod()

    # Annualize the cumulative return using the geometric CAGR formula
    # 12 / n converts the total period into an annual growth rate
    cagr = cumulative_return ** (12 / n) - 1

    # Convert the result from decimal format to percentage
    return cagr * 100


# This function was written with the help of Claude
def calculate_max_drawdown(monthly_returns: pd.Series) -> float:
    if monthly_returns.empty:
        raise ValueError("No monthly returns available")

    # Value of the strategy after each month, starting from 1.0
    curve = (1 + monthly_returns).cumprod()

    # Highest value reached so far, with the starting capital (1.0) counting as a peak
    running_max = curve.cummax().clip(lower=1.0)

    # Drop from the last peak: 0 at a peak, negative below it
    drawdown = curve / running_max - 1

    worst = drawdown.min()

    if worst == 0:
        return 0

    return float(worst * 100)


def calculate_sharpe_ratio(monthly_returns: pd.Series) -> float:
    if monthly_returns.empty:
        raise ValueError("No monthly returns available")

    # Calculate the average monthly return
    mean_return = monthly_returns.mean()

    # Calculate the standard deviation of monthly returns
    std_return = monthly_returns.std()

    if std_return == 0:
        raise ValueError("Standard deviation cannot be zero")

    # Calculate the annualized Sharpe ratio
    sharpe_ratio = (mean_return / std_return) * np.sqrt(12)

    # Round the result to 2 decimal places
    return round(float(sharpe_ratio), 2)


def calculate_monthly_statistics(monthly_returns: pd.Series) -> dict:
    if monthly_returns.empty:
        raise ValueError("No monthly returns available")

    positive_months = (monthly_returns > 0).sum()

    negative_months = (monthly_returns <= 0).sum()

    # Calculate the percentage of positive months
    positive_months_ratio = (positive_months / len(monthly_returns)) * 100

    return {
        "positive_months": int(positive_months),
        "negative_months": int(negative_months),
        "positive_months_ratio": round(float(positive_months_ratio), 2)
    }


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

    strategy_ret = strategy_ret.dropna()

    return strategy_ret