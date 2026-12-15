# Factor Screener
 
A momentum factor screener for S&P 500 stocks. The app ranks every stock by its 12-month cumulative return, assigns deciles (1 = losers, 10 = winners), and displays the results in a sortable, filterable table.
 
## Tech Stack
 
**Backend**
 
- Python 3.12
- FastAPI
- SQLAlchemy (ORM)
- MySQL (via PyMySQL)
- pandas / numpy (momentum computation)
- yfinance (price data)
 
**Frontend**
 
- Vue.js 3 (Composition API, `<script setup>`)
- Vue Router
- Vite
- Lightweight Charts (TradingView)
 
## Project Structure
 
```
backend/
  app/
    api/router/      # FastAPI route handlers
    core/            # Business logic (momentum, deciles)
    data/
      models/        # SQLAlchemy models + query helpers
      tickers/       # S&P 500 ticker fetchers
      prices/        # Price data clients (yfinance)
    schemas/         # Pydantic response schemas
  seed.py            # Database seed script
frontend/
  src/
    views/           # Page components (Ranking, Detail, Backtest)
    components/      # Shared components (NavBar)
    services/        # API client
    router/          # Vue Router config
    assets/          # Global CSS, logo
```
 
## Prerequisites
 
- Python 3.12+
- Node.js 22+
- MySQL 8+ (running, with an empty database created)
 
## Installation
 
### 1. Clone the repository
 
```bash
git clone https://github.com/RodrigoRico34/Factor-Screener.git
cd Factor-Screener
```
 
### 2. Backend setup
 
```bash
cd backend
python -m venv .venv
```
 
Activate the virtual environment:
 
```bash
# Windows
.venv\Scripts\activate
 
# macOS / Linux
source .venv/bin/activate
```
 
Install dependencies:
 
```bash
pip install -r requirements.txt
```
 
Create a `.env` file at the project root (next to `requirements.txt`):
 
```
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/factor_screener
```
 
Replace `user`, `password`, and `factor_screener` with your MySQL credentials and database name.
 
### 3. Frontend setup
 
```bash
cd frontend
npm install
```
 
Create a `.env.local` file inside `frontend/`:
 
```
VITE_API_URL=http://localhost:8000
```
 
## Usage
 
### Seed the database
 
The seed script imports S&P 500 tickers, fetches historical prices, computes momentum scores, and classifies deciles. Run it once before starting the app:
 
```bash
cd backend
python -m seed
```
 
This takes a few minutes (fetching ~500 tickers from yfinance).
 
### Start the backend
 
```bash
cd backend
uvicorn app.main:app --reload
```
 
The API runs at `http://localhost:8000`. Check `http://localhost:8000/docs` for the interactive Swagger UI.
 
### Start the frontend
 
```bash
cd frontend
npm run dev
```
 
## API Endpoints
 
Base URL: `http://localhost:8000`. No authentication is required.
 
| Method | URL | Description |
| --- | --- | --- |
| GET | [`/`](#get-) | Check that the API is running |
| GET | [`/stocks`](#get-stocks) | Ranking of all stocks (filter and sort) |
| GET | [`/stocks/{ticker}`](#get-stocksticker) | Momentum scores of one stock |
| GET | [`/sectors`](#get-sectors) | List of sectors |
| POST | [`/backtest`](#post-backtest) | Run the momentum strategy backtest |
| POST | [`/stocks/import`](#post-stocksimport) | Import the S&P 500 tickers |
| POST | [`/prices/import`](#post-pricesimport) | Import 5 years of prices |
| POST | [`/factors/compute`](#post-factorscompute) | Compute the momentum scores |
| POST | [`/factors/deciles`](#post-factorsdeciles) | Classify the stocks into deciles |
 
**Important points**
 
- Values in the examples below are illustrative.
- Scores (`score_1m`, `score_3m`, `score_6m`, `score_12m`) are decimals: `0.4521` means +45.21%. They are `null` when there is not enough price history.
- No endpoint expects a request body.
- Errors are returned as JSON with a `detail` message:
 
```json
{ "detail": "Database unavailable" }
```
 
The only exception is an unhandled server error, which returns `500` with the plain text `Internal Server Error`.
 
### GET /
 
Checks that the API is running. It does not check the database connection.
 
**Parameters:** none
 
**Response `200`**
 
```json
{ "status": "ok", "message": "Factor Screener API is running" }
```
 
**Errors:** none specific
 
### GET /stocks
 
Returns all stocks with their 12-month score and decile.
 
**Query parameters**
 
| Name | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `sector` | string | No | none | Keep only one sector (case-insensitive) |
| `sort_by` | string | No | `score_12m` | `ticker`, `name`, `sector`, `score_12m` or `decile` |
| `order` | string | No | `desc` | `asc` or `desc` (lowercase only) |
 
Stocks with no value for the sorted field are always placed last.
 
**Example:** `GET /stocks?sector=Energy&sort_by=ticker&order=asc`
 
**Response `200`**
 
```json
[
  {
    "ticker": "CVX",
    "name": "Chevron Corporation",
    "sector": "Energy",
    "score_12m": 0.084512,
    "decile": 5
  },
  {
    "ticker": "XOM",
    "name": "ExxonMobil",
    "sector": "Energy",
    "score_12m": 0.127304,
    "decile": 6
  }
]
```
 
An unknown sector returns an empty list `[]`, not an error.
 
**Errors**
 
| Code | Reason | `detail` |
| --- | --- | --- |
| 400 | Invalid `sort_by` | `Invalid sort_by 'foo'. Allowed values: ticker, name, sector, score_12m, decile` |
| 400 | Invalid `order` | `Invalid order 'foo'. Allowed values: asc, desc` |
| 503 | Database error | `Database unavailable` |
 
### GET /stocks/{ticker}
 
Returns the 1, 3, 6 and 12-month scores of one stock. The decile is not included, use `GET /stocks` to get it.
 
**Path parameters**
 
| Name | Type | Required | Description |
| --- | --- | --- | --- |
| `ticker` | string | Yes | Stock ticker, case-insensitive (e.g. `AAPL`, `BRK.B`) |
 
**Example:** `GET /stocks/AAPL`
 
**Response `200`**
 
```json
{
  "ticker": "AAPL",
  "name": "Apple Inc.",
  "sector": "Information Technology",
  "score_1m": 0.021345,
  "score_3m": 0.087412,
  "score_6m": 0.153208,
  "score_12m": 0.241876
}
```
 
**Errors**
 
| Code | Reason | `detail` |
| --- | --- | --- |
| 404 | Unknown ticker | `Ticker 'ZZZ' not found` |
| 503 | Database error | `Database unavailable` |
 
### GET /sectors
 
Returns the sectors found in the database, without duplicates, in alphabetical order.
 
**Parameters:** none
 
**Response `200`**
 
```json
["Communication Services", "Consumer Discretionary", "Energy"]
```
 
**Errors**
 
| Code | Reason | `detail` |
| --- | --- | --- |
| 503 | Database error | `Database unavailable` |
 
### POST /backtest
 
Simulates a strategy that each month buys decile 10 (winners) and shorts decile 1 (losers), then returns its performance. Nothing is saved in the database.
 
**Parameters:** none
 
**Response `200`**
 
```json
{
  "annualized_return": 6.482913,
  "sharpe_ratio": 0.41,
  "positive_months": 27,
  "negative_months": 20,
  "positive_months_ratio": 57.45
}
```
 
| Field | Description |
| --- | --- |
| `annualized_return` | Annualized return, already in percent (`6.48` means 6.48%), not rounded |
| `sharpe_ratio` | Annualized Sharpe ratio |
| `positive_months` | Number of months with a return above 0 |
| `negative_months` | Number of months with a return of 0 or below |
| `positive_months_ratio` | Share of positive months, in percent |
 
**Errors**
 
| Code | Reason | `detail` |
| --- | --- | --- |
| 500 | No prices in the database, not enough history, or database error | `Backtest calculation failed. Please try again later.` |
 
### Data import endpoints
 
These endpoints fill the database. The seed script already does the same work, so the frontend does not need them. If you call them manually, follow this order:
 
1. `POST /stocks/import`
2. `POST /prices/import`
3. `POST /factors/compute`
4. `POST /factors/deciles`
 
### POST /stocks/import
 
Downloads the S&P 500 list from GitHub, then creates or updates the stocks.
 
**Parameters:** none
 
**Response `200`** (`imported`: number of stocks created or updated)
 
```json
{ "imported": 503 }
```
 
A stock that cannot be saved is logged and skipped. `"imported": 0` therefore means that nothing was saved, for example because the database is unavailable.
 
**Errors**
 
| Code | Reason | Response |
| --- | --- | --- |
| 500 | Ticker list cannot be downloaded or read | `Internal Server Error` (plain text) |
| 503 | Database error when saving | `Database unavailable` |
 
### POST /prices/import
 
Downloads 5 years of daily prices from Yahoo Finance for all stocks in the database. The request stays open until the import is finished, which takes a few minutes.
 
**Parameters:** none
 
**Response `200`** (`imported`: number of prices saved, `skipped`: always `0`)
 
```json
{ "imported": 612480, "skipped": 0 }
```
 
**Errors**
 
| Code | Reason | Response |
| --- | --- | --- |
| 500 | Yahoo Finance download failed or returned no data | `Internal Server Error` (plain text) |
| 503 | Database error | `Database unavailable` |
 
### POST /factors/compute
 
Computes the 1, 3, 6 and 12-month momentum of each stock for the most recent month.
 
**Parameters:** none
 
**Response `200`** (`computed`: number of stocks with at least one score, `0` if there are no prices)
 
```json
{ "computed": 503 }
```
 
**Errors**
 
| Code | Reason | `detail` |
| --- | --- | --- |
| 503 | Database error | `Database unavailable` |
 
### POST /factors/deciles
 
Classifies the stocks from 1 (losers) to 10 (winners) using their 12-month momentum.
 
**Parameters:** none
 
**Response `200`** (`classified`: number of stocks with a decile, `0` if no score has been computed)
 
```json
{ "classified": 498 }
```
 
**Errors**
 
| Code | Reason | `detail` |
| --- | --- | --- |
| 503 | Database error | `Database unavailable` |
 
