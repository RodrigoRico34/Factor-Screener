from sqlalchemy.orm import Session
import pandas as pd
import logging

from app.data.models.price import read_all_prices
from app.data.models.factor import (
    Factor,
    get_factor,
    create_factor,
    update_factor_momentum,
    read_factors_by_date,
    update_factor_decile,
    get_latest_factor_date,
)

logger = logging.getLogger(__name__)

def build_monthly_prices(db: Session) -> pd.DataFrame:
    """
    Read all daily prices from the database and return one price per month.

    The result has one row per month-end and one column per stock (stocks_id).
    Returns an empty DataFrame if there are no prices.
    """
    all_prices = read_all_prices(db)

    if not all_prices:
        return pd.DataFrame()

    df = pd.DataFrame(all_prices, columns=["stocks_id", "date", "close"])
    df["close"] = df["close"].astype(float)

    pivot = df.pivot(index="date", columns="stocks_id", values="close").sort_index()
    pivot.index = pd.to_datetime(pivot.index)

    # Resample to monthly (last trading day of each month)
    monthly = pivot.resample("ME").last()

    return monthly


def compute_momentum(monthly: pd.DataFrame, months: int) -> pd.DataFrame:
    """
    Compute the simple return over the last `months` months for every stock.

    Pure calculation, no database access. Formula: (price / price_months_ago) - 1.
    Keeps the same dates as `monthly`; the first `months` rows are NaN.
    """
    momentum = (monthly / monthly.shift(months)) - 1

    return momentum


def compute_momentum_core(db: Session):
    """
    Compute the 12-month momentum of each stock and save it in the database.

    Only the most recent month is stored. Creates or updates one row per stock
    in the factors table. Returns {"computed": number_of_stocks_saved}.
    """
    monthly = build_monthly_prices(db)

    if monthly.empty:
        return {"computed": 0}

    momentum_12m = compute_momentum(monthly, 12)

    # Drop rows where we don't have 12 months of history
    momentum_12m = momentum_12m.dropna(how="all")

    count = 0
    last_date = momentum_12m.index[-1].date()

    for stocks_id in momentum_12m.columns:
        # Get this stock's momentum value at the most recent month
        value = momentum_12m.loc[momentum_12m.index[-1], stocks_id]

        # Skip stocks with insufficient history (NaN momentum)
        if pd.isna(value):
            continue

        existing = get_factor(db, int(stocks_id), last_date)
        if existing:
            update_factor_momentum(existing, round(float(value), 6))
        else:
            create_factor(db, int(stocks_id), last_date, round(float(value), 6))

        count += 1

    db.commit()
    return {"computed": count}


def classify_deciles_core(db: Session):
    """
    Rank the stocks of the latest date into deciles based on momentum_12m.

    Decile 1 = worst performers, decile 10 = best performers. Saves the decile
    in the database. Returns {"classified": number_of_stocks_classified}.
    """
    # Get the most recent date that has momentum values
    latest = get_latest_factor_date(db)

    if not latest:
        return {"classified": 0}

    factors = read_factors_by_date(db, latest)

    # Build a Series of momentum values indexed by factor ID
    data = {f.id: f.momentum_12m for f in factors if f.momentum_12m is not None}

    if not data:
        return {"classified": 0}

    series = pd.Series(data)

    # Classify into deciles (1 = worst, 10 = best)
    deciles = pd.qcut(series, 10, labels=range(1, 11), duplicates="drop")

    factor_by_id = {f.id: f for f in factors}

    count = 0
    for factor_id, decile in deciles.items():
        update_factor_decile(factor_by_id[factor_id], int(decile))
        count += 1

    db.commit()
    return {"classified": count}


def get_latest_factors_map(db: Session) -> dict:
    """
    Return a dict {stocks_id: Factor} for the most recent factor date.
    """
    latest = get_latest_factor_date(db)
    if not latest:
        return {}
    factors = read_factors_by_date(db, latest)
    return {f.stocks_id: f for f in factors}