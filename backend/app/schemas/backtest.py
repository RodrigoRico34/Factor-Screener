from pydantic import BaseModel


class BacktestResponse(BaseModel):
    annualized_return: float
    sharpe_ratio: float
    positive_months: int
    negative_months: int
    positive_months_ratio: float