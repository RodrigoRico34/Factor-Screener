from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

from app.core import factors
from app.core.factors import compute_momentum, classify_deciles_core


# ---------------------------------------------------------------------------
# compute_momentum (pure calculation, no database)
# ---------------------------------------------------------------------------

def monthly_frame(values: dict) -> pd.DataFrame:
    """Build a month-end price table from {column: [prices...]}."""
    length = len(next(iter(values.values())))
    dates = pd.date_range("2024-01-31", periods=length, freq="ME")
    return pd.DataFrame(values, index=dates)


def test_momentum_one_month():
    # 100 -> 110 is +10%, 110 -> 99 is -10%
    monthly = monthly_frame({1: [100, 110, 99]})

    momentum = compute_momentum(monthly, 1)

    assert pd.isna(momentum[1].iloc[0])
    assert momentum[1].iloc[1] == pytest.approx(0.10)
    assert momentum[1].iloc[2] == pytest.approx(-0.10)


def test_momentum_three_months():
    # 133.1 / 100 - 1 = 0.331
    monthly = monthly_frame({1: [100, 110, 121, 133.1]})

    momentum = compute_momentum(monthly, 3)

    assert momentum[1].iloc[3] == pytest.approx(0.331)


def test_momentum_twelve_months_and_first_rows_are_empty():
    # Price is 100 for 12 months, then 120 on the 13th month -> +20% over 12 months
    monthly = monthly_frame({1: [100] * 12 + [120]})

    momentum = compute_momentum(monthly, 12)

    assert momentum[1].iloc[:12].isna().all()
    assert momentum[1].iloc[12] == pytest.approx(0.20)


def test_momentum_keeps_each_stock_independent():
    # Stock 1 doubles, stock 2 is cut in half
    monthly = monthly_frame({1: [100, 200], 2: [100, 50]})

    momentum = compute_momentum(monthly, 1)

    assert momentum[1].iloc[1] == pytest.approx(1.0)
    assert momentum[2].iloc[1] == pytest.approx(-0.5)


def test_momentum_keeps_the_same_shape_as_the_prices():
    monthly = monthly_frame({1: [100, 110, 120], 2: [50, 55, 60]})

    momentum = compute_momentum(monthly, 1)

    assert momentum.shape == monthly.shape
    assert momentum.index.equals(monthly.index)


# ---------------------------------------------------------------------------
# classify_deciles_core
# The database functions are replaced by fakes: factors are simple objects kept in a list.
# ---------------------------------------------------------------------------

LATEST = date(2024, 12, 31)


def make_factors(momentums: list) -> list:
    return [
        SimpleNamespace(id=i + 1, momentum_12m=m, decile=None)
        for i, m in enumerate(momentums)
    ]


def patch_database(monkeypatch, factor_list, latest=LATEST):
    monkeypatch.setattr(factors, "get_latest_factor_date", lambda db: latest)
    monkeypatch.setattr(factors, "read_factors_by_date", lambda db, d: factor_list)
    monkeypatch.setattr(
        factors, "update_factor_decile",
        lambda factor, decile: setattr(factor, "decile", decile),
    )


FAKE_DB = SimpleNamespace(commit=lambda: None)


def test_deciles_ten_stocks_get_ten_different_deciles(monkeypatch):
    # Momentum 1%, 2%, ... 10%: the worst stock gets decile 1, the best gets decile 10
    factor_list = make_factors([0.01 * i for i in range(1, 11)])
    patch_database(monkeypatch, factor_list)

    result = classify_deciles_core(FAKE_DB)

    assert result == {"classified": 10}
    assert [f.decile for f in factor_list] == list(range(1, 11))


def test_deciles_twenty_stocks_two_per_decile(monkeypatch):
    factor_list = make_factors([0.01 * i for i in range(1, 21)])
    patch_database(monkeypatch, factor_list)

    classify_deciles_core(FAKE_DB)

    # Stocks 1 and 2 -> decile 1, stocks 3 and 4 -> decile 2, ... stocks 19 and 20 -> decile 10
    assert [f.decile for f in factor_list] == [(i + 1) // 2 for i in range(1, 21)]


def test_deciles_order_does_not_depend_on_input_order(monkeypatch):
    # Same ten momentums, shuffled: the decile must still follow the momentum value
    momentums = [0.05, 0.10, 0.01, 0.07, 0.03, 0.09, 0.02, 0.08, 0.06, 0.04]
    factor_list = make_factors(momentums)
    patch_database(monkeypatch, factor_list)

    classify_deciles_core(FAKE_DB)

    expected = [int(round(m * 100)) for m in momentums]
    assert [f.decile for f in factor_list] == expected


def test_deciles_skip_stocks_without_momentum(monkeypatch):
    factor_list = make_factors([0.01 * i for i in range(1, 11)] + [None, None])
    patch_database(monkeypatch, factor_list)

    result = classify_deciles_core(FAKE_DB)

    assert result == {"classified": 10}
    assert factor_list[10].decile is None
    assert factor_list[11].decile is None


def test_deciles_return_zero_when_there_is_no_factor_date(monkeypatch):
    patch_database(monkeypatch, [], latest=None)

    assert classify_deciles_core(FAKE_DB) == {"classified": 0}


def test_deciles_return_zero_when_no_stock_has_momentum(monkeypatch):
    factor_list = make_factors([None, None, None])
    patch_database(monkeypatch, factor_list)

    assert classify_deciles_core(FAKE_DB) == {"classified": 0}
