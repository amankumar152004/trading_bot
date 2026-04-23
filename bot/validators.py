"""Input validation helpers."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from bot.exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    value = (symbol or "").strip().upper()
    if not value:
        raise ValidationError("Symbol is required.")
    if not value.isalnum():
        raise ValidationError("Symbol must be alphanumeric, for example BTCUSDT.")
    return value


def normalize_side(side: str) -> str:
    value = (side or "").strip().upper()
    if value not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return value


def normalize_order_type(order_type: str) -> str:
    value = (order_type or "").strip().upper()
    if value not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET or LIMIT.")
    return value


def normalize_positive_decimal(value: str | float | int, field_name: str) -> str:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")

    normalized = format(decimal_value.normalize(), "f")
    return normalized.rstrip("0").rstrip(".") if "." in normalized else normalized


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float | int,
    price: str | float | int | None,
) -> dict[str, str | None]:
    normalized_order_type = normalize_order_type(order_type)
    normalized_price = None

    if normalized_order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        normalized_price = normalize_positive_decimal(price, "Price")
    elif price is not None:
        normalized_price = normalize_positive_decimal(price, "Price")

    return {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "order_type": normalized_order_type,
        "quantity": normalize_positive_decimal(quantity, "Quantity"),
        "price": normalized_price,
    }

