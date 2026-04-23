# Binance Futures Testnet Trading Bot

Small Python CLI application for placing `MARKET` and `LIMIT` orders on Binance USDT-M Futures Testnet using signed REST calls.

## Features

- Places `MARKET` and `LIMIT` orders on Binance Futures Testnet
- Supports both `BUY` and `SELL`
- Validates CLI input before sending requests
- Includes a guided interactive CLI mode with friendly validation prompts
- Uses a separate API client layer, order service layer, and CLI layer
- Logs API requests, responses, and errors to a file
- Handles validation issues, Binance API errors, and network failures cleanly
- Uses only the Python standard library, so there are no required third-party packages

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  logs/
    .gitkeep
  cli.py
  README.md
  requirements.txt
  .env.example
```

## Setup

1. Create and activate a Python 3 virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create Binance Futures Testnet API credentials.
4. Export credentials in your shell:

```bash
set BINANCE_API_KEY=your_testnet_api_key
set BINANCE_API_SECRET=your_testnet_api_secret
```

PowerShell alternative:

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

## Usage

### Market order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Limit order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000
```

### Custom log file

```bash
python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01 --log-file logs/market_order.log
```

### Interactive mode

```bash
python cli.py --interactive
```

You can also run `python cli.py` with missing fields and the CLI will guide you through the remaining inputs interactively.

## Output

The CLI prints:

- order request summary
- order response details
- success or failure message
- guided re-prompts when interactive inputs are invalid

The log file captures:

- outbound API request metadata
- inbound API responses
- validation failures
- Binance API errors
- network exceptions

## Assumptions

- The bot targets Binance USDT-M Futures Testnet only.
- `LIMIT` orders are submitted with `timeInForce=GTC`.
- API credentials are supplied through environment variables.
- `requirements.txt` is intentionally minimal because the implementation uses only the Python standard library.

## Notes on Deliverables

- The application code, README, and requirements file are included.
- A `logs/` directory is included for generated runtime logs.
- Generated sample logs are included at `logs/market_order.log` and `logs/limit_order.log`.
