"""Custom exceptions for the trading bot."""


class TradingBotError(Exception):
    """Base exception for application-level errors."""


class ValidationError(TradingBotError):
    """Raised when CLI or business input is invalid."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an API error."""

    def __init__(self, message: str, *, status_code: int | None = None, payload: dict | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload or {}


class NetworkError(TradingBotError):
    """Raised when network communication fails."""

