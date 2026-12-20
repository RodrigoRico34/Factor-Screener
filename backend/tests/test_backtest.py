import numpy as np
import pandas as pd
import pytest

from app.core import backtest
from app.core.backtest import (
    calculate_annualized_return,
    calculate_sharpe_ratio,
    calculate_monthly_statistics,
    run_backtest_core,
    calculate_max_drawdown
)


# ---------------------------------------------------------------------------
# calculate_annualized_return
# ---------------------------------------------------------------------------

def test_annualized_return_twelve_months_at_one_percent():
    # 12 months at +1% -> 1.01^12 = 1.12683, so +12.683% over exactly one year
    returns = pd.Series([0.01] * 12)

    assert calculate_annualized_return(returns) == pytest.approx(12.6825, abs=1e-3)


def test_annualized_return_six_months_is_scaled_to_a_year():
    # 6 months at +1% -> 1.01^6 = 1.06152, annualized: 1.06152^(12/6) = 1.01^12 = 1.12683
    returns = pd.Series([0.01] * 6)

    assert calculate_annualized_return(returns) == pytest.approx(12.6825, abs=1e-3)


def test_annualized_return_twelve_months_at_minus_one_percent():
    # 0.99^12 = 0.88638, so -11.362% over one year
    returns = pd.Series([-0.01] * 12)

    assert calculate_annualized_return(returns) == pytest.approx(-11.3615, abs=1e-3)


def test_annualized_return_is_zero_when_nothing_moves():
    returns = pd.Series([0.0] * 12)

    assert calculate_annualized_return(returns) == pytest.approx(0.0)


def test_annualized_return_raises_on_empty_series():
    with pytest.raises(ValueError):
        calculate_annualized_return(pd.Series([], dtype=float))


# ---------------------------------------------------------------------------
# calculate_sharpe_ratio
# ---------------------------------------------------------------------------

def test_sharpe_ratio_known_value():
    # returns 1% and 3%: mean = 0.02, sample std = sqrt(0.0002) = 0.014142
    # monthly ratio = 1.41421, times sqrt(12) = 3.4641 -> 4.899, rounded to 4.9
    returns = pd.Series([0.01, 0.03])

    assert calculate_sharpe_ratio(returns) == 4.9


def test_sharpe_ratio_is_negative_when_returns_are_negative():
    returns = pd.Series([-0.01, -0.03])

    assert calculate_sharpe_ratio(returns) == -4.9


def test_sharpe_ratio_is_zero_when_mean_return_is_zero():
    returns = pd.Series([0.01, -0.01])

    assert calculate_sharpe_ratio(returns) == 0.0


def test_sharpe_ratio_raises_when_std_is_zero():
    # 0.5 is exact in binary, so the standard deviation is exactly 0
    returns = pd.Series([0.5, 0.5, 0.5])

    with pytest.raises(ValueError):
        calculate_sharpe_ratio(returns)


def test_sharpe_ratio_raises_on_empty_series():
    with pytest.raises(ValueError):
        calculate_sharpe_ratio(pd.Series([], dtype=float))


# ---------------------------------------------------------------------------
# calculate_monthly_statistics
# ---------------------------------------------------------------------------

def test_monthly_statistics_counts_positive_and_negative_months():
    # A month at exactly 0 counts as negative (the code uses <= 0)
    returns = pd.Series([0.02, -0.01, 0.03, 0.0])

    stats = calculate_monthly_statistics(returns)

    assert stats == {
        "positive_months": 2,
        "negative_months": 2,
        "positive_months_ratio": 50.0,
    }


def test_monthly_statistics_all_months_positive():
    returns = pd.Series([0.01, 0.02, 0.03])

    stats = calculate_monthly_statistics(returns)

    assert stats["positive_months"] == 3
    assert stats["negative_months"] == 0
    assert stats["positive_months_ratio"] == 100.0


def test_monthly_statistics_ratio_is_rounded_to_two_decimals():
    # 1 positive month out of 3 -> 33.333...% rounded to 33.33
    returns = pd.Series([0.01, -0.01, -0.02])

    assert calculate_monthly_statistics(returns)["positive_months_ratio"] == 33.33


def test_monthly_statistics_returns_plain_python_ints():
    stats = calculate_monthly_statistics(pd.Series([0.01, -0.01]))

    assert isinstance(stats["positive_months"], int)
    assert isinstance(stats["negative_months"], int)


def test_monthly_statistics_raises_on_empty_series():
    with pytest.raises(ValueError):
        calculate_monthly_statistics(pd.Series([], dtype=float))


# ---------------------------------------------------------------------------
# run_backtest_core
# The database is replaced by a fake price table (monkeypatch swaps build_monthly_prices).
# The tests below were partly written with the help of Claude
# ---------------------------------------------------------------------------

def make_prices(months: int) -> pd.DataFrame:
    """
    10 stocks (ids 1 to 10) on month-end dates. Stock i grows by i% every month,
    so stock 10 always has the best 12-month momentum (decile 10) and stock 1 the worst (decile 1).
    """
    dates = pd.date_range("2024-01-31", periods=months, freq="ME")
    prices = {
        i: 100 * (1 + 0.01 * i) ** np.arange(months)
        for i in range(1, 11)
    }
    return pd.DataFrame(prices, index=dates)


def test_backtest_long_best_short_worst(monkeypatch):
    # Every month: long stock 10 (+10%), short stock 1 (+1%) -> 0.10 - 0.01 = +9%
    prices = make_prices(16)
    monkeypatch.setattr(backtest, "build_monthly_prices", lambda db: prices)

    result = run_backtest_core(db=None)

    # Momentum needs 12 months, and the last month has no "next month", so 16 - 12 - 1 = 3 values
    assert len(result) == 3
    assert result.to_numpy() == pytest.approx([0.09, 0.09, 0.09], abs=1e-9)


def test_backtest_uses_next_month_return_not_current_month(monkeypatch):
    # Same prices, but the winner (stock 10) crashes by 50% in the 15th month (index 14).
    # The deciles computed at month 13 must be applied to month 14, so that month's
    # strategy return is long -50% minus short +1% = -51%.
    # If the code looked at the current month instead, this value would still be +9%.
    prices = make_prices(15)
    prices.iloc[14, prices.columns.get_loc(10)] = prices.iloc[13][10] * 0.5
    monkeypatch.setattr(backtest, "build_monthly_prices", lambda db: prices)

    result = run_backtest_core(db=None)

    assert len(result) == 2
    assert result.iloc[0] == pytest.approx(0.09, abs=1e-9)
    assert result.iloc[1] == pytest.approx(-0.51, abs=1e-9)


def test_backtest_dates_are_the_month_when_the_position_is_opened(monkeypatch):
    prices = make_prices(16)
    monkeypatch.setattr(backtest, "build_monthly_prices", lambda db: prices)

    result = run_backtest_core(db=None)

    # First usable month is index 12 (first month with a 12-month momentum)
    assert result.index[0] == prices.index[12]
    assert result.index[-1] == prices.index[14]


def test_backtest_raises_when_there_are_no_prices(monkeypatch):
    monkeypatch.setattr(backtest, "build_monthly_prices", lambda db: pd.DataFrame())

    with pytest.raises(ValueError):
        run_backtest_core(db=None)


def test_backtest_result_works_with_the_metric_functions(monkeypatch):
    # The Series returned by the backtest is what the router passes to the metric functions
    prices = make_prices(16)
    monkeypatch.setattr(backtest, "build_monthly_prices", lambda db: prices)

    result = run_backtest_core(db=None)

    # 3 months at +9%: 1.09^3 = 1.295, annualized 1.295^(12/3) = 1.09^12 = 2.8127 -> +181.27%
    assert calculate_annualized_return(result) == pytest.approx(181.27, abs=0.01)
    assert calculate_monthly_statistics(result)["positive_months"] == 3

# ---------------------------------------------------------------------------
# calculate_max_drawdown
# ---------------------------------------------------------------------------

def test_max_drawdown_returns_zero_when_returns_are_always_positive():
    returns = pd.Series([0.10, 0.05, 0.02])

    assert calculate_max_drawdown(returns) == 0.0


def test_max_drawdown_calculates_simple_drawdown():
    # Capital: 1.0 -> 1.2 -> 0.9 = -25%
    returns = pd.Series([0.20, -0.25])

    assert calculate_max_drawdown(returns) == pytest.approx(-25.0)


def test_max_drawdown_uses_previous_peak():
    # Capital: 1.0 -> 1.2 -> 1.08 -> 1.3 -> 1.04
    # Maximum drawdown: 1.04 / 1.3 - 1 = -20%
    returns = pd.Series([0.20, -0.10, 1.3 / 1.08 - 1, -0.20])

    assert calculate_max_drawdown(returns) == pytest.approx(-20.0)


def test_max_drawdown_uses_initial_capital_as_peak():
    # Capital: 1.0 -> 0.9 -> 0.8 = -20%
    returns = pd.Series([-0.10, -0.1111111111111111])

    assert calculate_max_drawdown(returns) == pytest.approx(-20.0)


def test_max_drawdown_returns_python_float():
    returns = pd.Series([0.10, -0.20])

    result = calculate_max_drawdown(returns)

    assert isinstance(result, float)


def test_max_drawdown_raises_on_empty_series():
    with pytest.raises(ValueError):
        calculate_max_drawdown(pd.Series([], dtype=float))
