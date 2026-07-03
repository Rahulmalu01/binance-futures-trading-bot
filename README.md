# Binance Futures Testnet Trading Bot

A Python 3.12 CLI application for placing MARKET and LIMIT orders on Binance USDT-M Futures Testnet. It uses direct REST API calls, HMAC SHA-256 request signing, validation, structured logging, and reusable client/service layers.

## Features

- MARKET and LIMIT orders
- BUY and SELL sides
- Typer CLI with Rich output
- Input validation
- Signed Binance Futures REST requests
- API and network exception handling
- Request/response/error logging
- Unit tests for validators

## Project Structure

```text
binance-futures-trading-bot/
├── bot/
│   ├── __init__.py
│   ├── client.py
│   ├── exceptions.py
│   ├── logging_config.py
│   ├── orders.py
│   └── validators.py
├── logs/
├── tests/
│   └── test_validators.py
├── cli.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.12
- Binance Futures Testnet API key and secret

## Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd binance-futures-trading-bot
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure credentials

Copy `.env.example` to `.env` and add your testnet credentials.

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

Never commit `.env` or real API secrets.

## Usage

### MARKET BUY

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### MARKET SELL

```bash
python cli.py order --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### LIMIT BUY

```bash
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

### LIMIT SELL

```bash
python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000
```

Choose a testnet-valid quantity and price. Binance symbol filters may reject values that do not match the symbol's quantity or price rules.

## Logging

The app writes API request metadata, API responses, and errors to:

```text
logs/trading_bot.log
```

The API secret and signature are not logged.

For submission, execute at least one MARKET and one LIMIT order and include the resulting log evidence. You may copy the relevant log sections into separate files named `market_order.log` and `limit_order.log`.

## Tests

```bash
pytest
```

## Assumptions

- The application targets USDT-M Futures.
- Symbols are expected to end in `USDT`.
- LIMIT orders use `GTC`.
- The task-provided testnet base URL is the default and can be changed through `BINANCE_BASE_URL`.
- API credentials are loaded from environment variables.

## Security

- Credentials are stored in `.env`.
- `.env` is excluded through `.gitignore`.
- API secrets and request signatures are not written to logs.

## Disclaimer

This project is intended for Binance Futures Testnet demonstration and application evaluation only.
