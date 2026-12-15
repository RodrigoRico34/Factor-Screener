import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.backtest import (
    run_backtest_core,
    calculate_annualized_return,
    calculate_sharpe_ratio,
    calculate_monthly_statistics,
    calculate_max_drawdown
)
from app.data.database import get_db
from app.schemas.backtest import BacktestResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/backtest", response_model=BacktestResponse)
def run_backtest(db: Session = Depends(get_db)):
    try:
        monthly_returns = run_backtest_core(db)

        annualized_return = calculate_annualized_return(monthly_returns)
        sharpe_ratio = calculate_sharpe_ratio(monthly_returns)
        monthly_stats = calculate_monthly_statistics(monthly_returns)
        max_drawdown = calculate_max_drawdown(monthly_returns)

        return {
            "annualized_return": annualized_return,
            "sharpe_ratio": sharpe_ratio,
            "positive_months": monthly_stats["positive_months"],
            "negative_months": monthly_stats["negative_months"],
            "positive_months_ratio": monthly_stats["positive_months_ratio"],
            "max_drawdown": max_drawdown
        }

    except Exception:
        logger.exception("Backtest calculation failed")
        raise HTTPException(
            status_code=500,
            detail="Backtest calculation failed. Please try again later."
        )