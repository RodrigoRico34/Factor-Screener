from pydantic import BaseModel


class Stock(BaseModel):
    ticker: str
    name: str
    sector: str


class StockRanking(Stock):
    score_12m: float | None = None
    decile: int | None = None

class StockDetail(Stock):
    score_1m: float | None = None
    score_3m: float | None = None
    score_6m: float | None = None
    score_12m: float | None = None
