"""Binance Futures Testnet API client."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from bot.exceptions import BinanceAPIError, NetworkError, ValidationError


class BinanceFuturesClient:
    """Minimal signed REST client for Binance USDT-M Futures Testnet."""

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        *,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 15,
    ) -> None:
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logging.getLogger(self.__class__.__name__)

        if not self.api_key or not self.api_secret:
            raise ValidationError("BINANCE_API_KEY and BINANCE_API_SECRET must be set.")

    def _sign_params(self, params: dict[str, Any]) -> dict[str, Any]:
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        signed_params = dict(params)
        signed_params["signature"] = signature
        return signed_params

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        request_params = dict(params or {})

        if signed:
            request_params["timestamp"] = int(time.time() * 1000)
            request_params["recvWindow"] = 5000
            request_params = self._sign_params(request_params)

        self.logger.info("API request | method=%s path=%s params=%s", method, path, self._redact(request_params))

        query_string = urlencode(request_params, doseq=True)
        request_url = f"{url}?{query_string}" if query_string else url
        request = Request(
            request_url,
            method=method.upper(),
            headers={"X-MBX-APIKEY": self.api_key},
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                status_code = response.getcode()
                raw_body = response.read().decode("utf-8")
        except HTTPError as exc:
            status_code = exc.code
            raw_body = exc.read().decode("utf-8", errors="replace")
            payload = self._decode_payload(raw_body)
            self.logger.info(
                "API response | method=%s path=%s status=%s payload=%s",
                method,
                path,
                status_code,
                payload,
            )
            message = payload.get("msg", "Binance API returned an error.")
            raise BinanceAPIError(message, status_code=status_code, payload=payload) from exc
        except URLError as exc:
            self.logger.exception("Network failure while calling Binance.")
            raise NetworkError(f"Network failure while calling Binance: {exc}") from exc

        payload = self._decode_payload(raw_body)
        self.logger.info(
            "API response | method=%s path=%s status=%s payload=%s",
            method,
            path,
            status_code,
            payload,
        )
        return payload

    @staticmethod
    def _redact(params: dict[str, Any]) -> dict[str, Any]:
        clean = dict(params)
        if "signature" in clean:
            clean["signature"] = "***redacted***"
        return clean

    @staticmethod
    def _decode_payload(raw_body: str) -> dict[str, Any]:
        try:
            return json.loads(raw_body)
        except json.JSONDecodeError:
            return {"raw": raw_body}

    def place_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/fapi/v1/order", params=payload, signed=True)

    def get_order(self, symbol: str, order_id: int) -> dict[str, Any]:
        return self._request(
            "GET",
            "/fapi/v1/order",
            params={"symbol": symbol, "orderId": order_id},
            signed=True,
        )
