"""Order placement service."""

from __future__ import annotations

import logging
from typing import Any

from bot.client import BinanceFuturesClient


class OrderService:
    """Business logic for placing Binance Futures orders."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client
        self.logger = logging.getLogger(self.__class__.__name__)

    def place_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": "RESULT",
        }

        if order_type == "LIMIT":
            payload["price"] = price
            payload["timeInForce"] = "GTC"

        response = self.client.place_order(payload)
        order_id = response.get("orderId")

        if order_id is None:
            self.logger.warning("Order response did not include orderId: %s", response)
            return response

        details = self.client.get_order(symbol, int(order_id))
        merged = dict(response)
        merged["details"] = details
        return merged

