"""CLI entry point for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import logging
import sys
from typing import Any

from bot.client import BinanceFuturesClient
from bot.exceptions import BinanceAPIError, NetworkError, TradingBotError, ValidationError
from bot.logging_config import configure_logging
from bot.orders import OrderService
from bot.validators import (
    normalize_order_type,
    normalize_positive_decimal,
    normalize_side,
    normalize_symbol,
    validate_order_inputs,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M).",
    )
    parser.add_argument("--symbol", help="Trading pair symbol, for example BTCUSDT")
    parser.add_argument("--side", help="Order side: BUY or SELL")
    parser.add_argument("--type", dest="order_type", help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", help="Order quantity, for example 0.001")
    parser.add_argument("--price", help="Limit price. Required for LIMIT orders.")
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Launch guided prompts instead of requiring all values as flags.",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Path to the log file. Defaults to logs/trading_bot.log",
    )
    return parser


def print_order_summary(order_request: dict[str, Any]) -> None:
    print("Order request summary")
    print(f"  Symbol: {order_request['symbol']}")
    print(f"  Side: {order_request['side']}")
    print(f"  Type: {order_request['order_type']}")
    print(f"  Quantity: {order_request['quantity']}")
    if order_request["price"] is not None:
        print(f"  Price: {order_request['price']}")


def print_order_response(order_response: dict[str, Any]) -> None:
    details = order_response.get("details", {})
    avg_price = details.get("avgPrice") or order_response.get("avgPrice") or "N/A"
    executed_qty = details.get("executedQty") or order_response.get("executedQty") or "N/A"
    status = details.get("status") or order_response.get("status") or "N/A"
    order_id = order_response.get("orderId", "N/A")

    print("Order response details")
    print(f"  Order ID: {order_id}")
    print(f"  Status: {status}")
    print(f"  Executed Quantity: {executed_qty}")
    print(f"  Average Price: {avg_price}")


def prompt_until_valid(prompt_text: str, validator) -> str:
    while True:
        value = input(prompt_text).strip()
        try:
            return validator(value)
        except ValidationError as exc:
            print(f"Invalid input: {exc}")


def collect_interactive_inputs() -> dict[str, str | None]:
    print("Interactive order entry")
    print("Press Ctrl+C to cancel.")

    symbol = prompt_until_valid("Symbol: ", normalize_symbol)
    side = prompt_until_valid("Side (BUY/SELL): ", normalize_side)
    order_type = prompt_until_valid("Order type (MARKET/LIMIT): ", normalize_order_type)
    quantity = prompt_until_valid("Quantity: ", lambda value: normalize_positive_decimal(value, "Quantity"))

    price = None
    if order_type == "LIMIT":
        price = prompt_until_valid("Price: ", lambda value: normalize_positive_decimal(value, "Price"))

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
    }


def collect_order_request(args: argparse.Namespace) -> dict[str, str | None]:
    required_values = [args.symbol, args.side, args.order_type, args.quantity]
    if args.interactive or not all(required_values):
        return collect_interactive_inputs()

    return validate_order_inputs(
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
    )


def run() -> int:
    parser = build_parser()
    args = parser.parse_args()

    configure_logging(args.log_file)
    logger = logging.getLogger("cli")

    try:
        order_request = collect_order_request(args)

        print_order_summary(order_request)
        client = BinanceFuturesClient()
        service = OrderService(client)
        order_response = service.place_order(**order_request)
        print_order_response(order_response)
        print("Order placed successfully.")
        logger.info("Order placement succeeded for symbol=%s orderId=%s", order_request["symbol"], order_response.get("orderId"))
        return 0

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"Validation error: {exc}", file=sys.stderr)
        return 2
    except BinanceAPIError as exc:
        logger.error("Binance API error: status=%s payload=%s message=%s", exc.status_code, exc.payload, exc)
        print(f"Binance API error: {exc}", file=sys.stderr)
        if exc.payload:
            print(f"Details: {exc.payload}", file=sys.stderr)
        return 3
    except NetworkError as exc:
        logger.error("Network error: %s", exc)
        print(f"Network error: {exc}", file=sys.stderr)
        return 4
    except KeyboardInterrupt:
        logger.info("Interactive session cancelled by user.")
        print("\nCancelled by user.", file=sys.stderr)
        return 130
    except TradingBotError as exc:
        logger.exception("Application error: %s", exc)
        print(f"Application error: {exc}", file=sys.stderr)
        return 5
    except Exception as exc:  # pragma: no cover
        logger.exception("Unexpected error: %s", exc)
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(run())
