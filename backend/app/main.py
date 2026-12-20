from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.errors import register_error_handlers
from app.api.router.stocks import router as stocks_router
from app.api.router.prices import router as prices_router
from app.api.router.sectors import router as sectors_router
from app.api.router.factors import router as factors_router
from app.api.router.backtest import router as backtest_router

app = FastAPI(
    title="Factor Screener",
    description="S&P 500 Momentum Factor Screener API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

app.include_router(stocks_router)
app.include_router(prices_router)
app.include_router(sectors_router)
app.include_router(factors_router)
app.include_router(backtest_router)


@app.get("/")
def health_check():
    """Health check endpoint to verify the server is running."""
    return {"status": "ok", "message": "Factor Screener API is running"}
