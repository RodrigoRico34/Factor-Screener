from pydantic import BaseModel
from datetime import datetime


class BacktestResponse(BaseModel):
    annualized_return: float
    sharpe_ratio: float
    positive_months: int
    negative_months: int
    positive_months_ratio: float
    max_drawdown: float
