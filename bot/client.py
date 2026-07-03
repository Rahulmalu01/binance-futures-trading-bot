import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

import httpx

from bot.exceptions import BinanceAPIError, NetworkError
from bot.logging_config import setup_logging

logger = setup_logging()

class BinanceFuturesClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str,
        timeout: float = 15.0,
    ):
        if not api_key or not api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET are required.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(timeout=timeout)

    def _sign(self, params: dict) -> str:
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _safe_params(self, params: dict) -> dict:
        return {k: v for k, v in params.items() if k != "signature"}

    def signed_request(self, method: str, endpoint: str, params: dict) -> dict:
        request_params = dict(params)
        request_params["timestamp"] = int(time.time() * 1000)
        request_params["recvWindow"] = 5000
        request_params["signature"] = self._sign(request_params)

        url = f"{self.base_url}{endpoint}"
        headers = {"X-MBX-APIKEY": self.api_key}

        logger.info(
            "API_REQUEST | method=%s | endpoint=%s | params=%s",
            method,
            endpoint,
            json.dumps(self._safe_params(request_params), sort_keys=True),
        )

        try:
            response = self.client.request(
                method=method,
                url=url,
                params=request_params,
                headers=headers,
            )
        except httpx.RequestError as exc:
            logger.exception("NETWORK_ERROR | endpoint=%s", endpoint)
            raise NetworkError(f"Network request failed: {exc}") from exc

        try:
            data = response.json()
        except ValueError as exc:
            logger.error(
                "INVALID_RESPONSE | status=%s | body=%s",
                response.status_code,
                response.text[:1000],
            )
            raise BinanceAPIError("Binance returned a non-JSON response.") from exc

        logger.info(
            "API_RESPONSE | status=%s | body=%s",
            response.status_code,
            json.dumps(data, sort_keys=True),
        )

        if response.is_error:
            code = data.get("code", response.status_code) if isinstance(data, dict) else response.status_code
            message = data.get("msg", "Unknown API error") if isinstance(data, dict) else str(data)
            raise BinanceAPIError(f"Binance API error {code}: {message}")

        return data

    def close(self) -> None:
        self.client.close()
