from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, Dict, Any
from app.core.config import settings
from app.core.logging import logger
from .base_provider import BaseProvider

class GoldApiProvider(BaseProvider):
    """
    Official GoldAPI.io Integration.
    Base URL: https://www.goldapi.io
    Authentication header: x-access-token
    Supports: /api/XAU/USD, /api/XAG/USD, /api/XAU/INR, /api/XAG/INR
    Returns real quotes with raw timestamps, bid, ask, price_gram_24k, price_gram_22k, price_gram_18k.
    """
    def __init__(self):
        super().__init__(name="GoldAPI.io", base_url="https://www.goldapi.io")
        self.last_status_code: Optional[int] = None
        self.rate_limit_limit: Optional[int] = None
        self.rate_limit_remaining: Optional[int] = None
        self.rate_limit_reset: Optional[int] = None

    def get_api_key(self) -> str:
        return settings.GOLDAPI_IO_API_KEY or settings.GOLDAPI_DEV_API_KEY

    async def get_latest_quote(self, symbol: str = "XAU/USD") -> Optional[Dict[str, Any]]:
        api_key = self.get_api_key()
        if not api_key:
            logger.warning("[GoldAPI.io] API key not configured.")
            return None

        # Clean symbol: e.g. "XAU/USD" -> metal="XAU", currency="USD"
        parts = symbol.replace("-", "/").split("/")
        metal = parts[0].upper()
        currency = parts[1].upper() if len(parts) > 1 else "USD"

        endpoint = f"/api/{metal}/{currency}"
        headers = {
            "x-access-token": api_key,
            "Content-Type": "application/json",
            "User-Agent": "BJ-Jewellers-Backend/1.0",
        }

        data = await self.fetch_with_retry(endpoint, headers=headers)
        if not data or "price" not in data:
            return None

        # Parse unix timestamp from provider
        try:
            if "timestamp" in data and data["timestamp"]:
                source_ts = datetime.fromtimestamp(int(data["timestamp"]), tz=timezone.utc)
            else:
                source_ts = datetime.now(timezone.utc)
        except Exception:
            source_ts = datetime.now(timezone.utc)

        # Troy ounce unit for raw metal quote
        return {
            "instrument": f"{metal}/{currency}",
            "provider": self.name,
            "market_type": "GLOBAL_SPOT" if currency == "USD" else "INR_SPOT",
            "currency": currency,
            "unit": "troy_ounce",
            "price": Decimal(str(data["price"])),
            "bid": Decimal(str(data.get("bid", data["price"]))) if data.get("bid") is not None else None,
            "ask": Decimal(str(data.get("ask", data["price"]))) if data.get("ask") is not None else None,
            "change_value": Decimal(str(data.get("ch", "0.0"))) if data.get("ch") is not None else None,
            "change_percent": Decimal(str(data.get("chp", "0.0"))) if data.get("chp") is not None else None,
            "is_indicative": False,
            "is_stale": False,
            "source_timestamp": source_ts,
            "price_gram_24k": Decimal(str(data["price_gram_24k"])) if "price_gram_24k" in data and data["price_gram_24k"] is not None else None,
            "price_gram_22k": Decimal(str(data["price_gram_22k"])) if "price_gram_22k" in data and data["price_gram_22k"] is not None else None,
            "price_gram_18k": Decimal(str(data["price_gram_18k"])) if "price_gram_18k" in data and data["price_gram_18k"] is not None else None,
            "open_price": Decimal(str(data["open_price"])) if "open_price" in data and data["open_price"] is not None else None,
            "high_price": Decimal(str(data["high_price"])) if "high_price" in data and data["high_price"] is not None else None,
            "low_price": Decimal(str(data["low_price"])) if "low_price" in data and data["low_price"] is not None else None,
            "raw": data,
        }
