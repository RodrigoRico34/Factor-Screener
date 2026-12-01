from pydantic import BaseModel
from datetime import date


class BacktestResponse(BaseModel):
    annualized_return: float
    sharpe_ratio: float
    max_drawdown: float
    drawdown_start_date: date
    drawdown_end_date: date
    positive_months: int
    negative_months: int
    positive_months_ratio: float