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

```text
backend/
  app/
    api/router/      # FastAPI route handlers
    core/            # Business logic (momentum, deciles, backtest)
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

### Docker (recommended)
- Docker Desktop or Docker Engine
- Docker Compose

### Manual installation
- Python 3.12+
- Node.js 22+
- MySQL 8+

## Getting Started with Docker

Docker Compose is the recommended way to run the application. It starts the MySQL database, backend, frontend and seed service.

### 1. Clone the repository

```bash
git clone https://github.com/RodrigoRico34/Factor-Screener.git
cd Factor-Screener
```

### 2. Start the application

From the project root, run:

```bash
docker compose up --build
```

This command builds the images and starts the application services.

The seed service automatically initializes an empty database by:
1. Importing the S&P 500 tickers.
2. Fetching historical prices from yfinance.
3. Computing momentum scores.
4. Classifying stocks into deciles.

The initial seed can take a few minutes because historical prices are fetched for approximately 500 stocks.

### 3. Access the application

Once the services are running:

- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API documentation (Swagger):** http://localhost:8000/docs

### 4. Stop the application

Press `Ctrl+C` in the terminal, or run:

```bash
docker compose down
```

To start the application again:

```bash
docker compose up
```

The MySQL data is persisted through the Docker volume, so stopping the containers does not normally require running the seed again.

---

## Manual Installation (without Docker)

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

Create a `.env` file in the backend directory:

```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/factor_screener
```

Replace `user`, `password` and `factor_screener` with your MySQL credentials and database name.

Make sure MySQL is running and the database exists before continuing.

### 3. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env.local` file inside `frontend/`:

```env
VITE_API_URL=http://localhost:8000
```

### 4. Seed the database

The seed script imports S&P 500 tickers, fetches historical prices, computes momentum scores and classifies deciles.

Run it once before starting the application:

```bash
cd backend
python -m seed
```

This can take a few minutes because historical prices are fetched from yfinance.

### 5. Start the backend

From the `backend/` directory:

```bash
uvicorn app.main:app --reload
```

The API runs at http://localhost:8000.

### 6. Start the frontend

From the `frontend/` directory, in another terminal:

```bash
npm run dev
```

The frontend runs at http://localhost:5173.

---

## API Endpoints

Base URL: `http://localhost:8000`

No authentication is required.

| Method | URL | Description |
| --- | --- | --- |
| GET | `/` | Check that the API is running |
| GET | `/stocks` | Ranking of all stocks (filter and sort) |
| GET | `/stocks/{ticker}` | Momentum scores of one stock |
| GET | `/sectors` | List of sectors |
| POST | `/backtest` | Run the momentum strategy backtest |
| POST | `/stocks/import` | Import the S&P 500 tickers |
| POST | `/prices/import` | Import historical prices |
| POST | `/factors/compute` | Compute the momentum scores |
| POST | `/factors/deciles` | Classify the stocks into deciles |
| GET | `/docs` | Access the interactive API documentation |
