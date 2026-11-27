from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, Dict, Any
from app.core.config import settings
from app.core.logging import logger
from .base_provider import BaseProvider

class MetalsDevProvider(BaseProvider):
    def __init__(self):
        super().__init__(name="Metals.dev", base_url="https://api.metals.dev/v1")

    async def get_latest_quote(self, symbol: str = "XAU/USD") -> Optional[Dict[str, Any]]:
        if not settings.METALS_DEV_API_KEY:
            logger.warning("[Metals.dev] API key not configured.")
            return None

        params = {
            "api_key": settings.METALS_DEV_API_KEY,
            "currency": "USD",
            "unit": "toz",
        }

        data = await self.fetch_with_retry("/latest", params=params)
        if not data or data.get("status") != "success" or "metals" not in data:
            return None

        metals = data["metals"]
        currencies = data.get("currencies", {})

        timestamps = data.get("timestamps", {})
        if "metal" in timestamps:
            try:
                source_ts = datetime.fromisoformat(timestamps["metal"].replace("Z", "+00:00")).astimezone(timezone.utc)
            except Exception:
                source_ts = datetime.now(timezone.utc)
        else:
            source_ts = datetime.now(timezone.utc)

        inr_per_usd = None
        if "INR" in currencies and currencies["INR"]:
            try:
                inr_per_usd = (Decimal("1.0") / Decimal(str(currencies["INR"]))).quantize(Decimal("0.0001"))
            except Exception:
                pass

        parts = symbol.replace("-", "/").split("/")
        metal_code = parts[0].upper()

        if metal_code in ("XAG", "SILVER"):
            price_val = metals.get("silver")
            inst_name = "XAG/USD"
        else:
            price_val = metals.get("gold")
            inst_name = "XAU/USD"

        if price_val is None:
            return None

        dec_price = Decimal(str(price_val))

        return {
            "instrument": inst_name,
            "provider": self.name,
            "market_type": "GLOBAL_SPOT",
            "currency": "USD",
            "unit": "troy_ounce",
            "price": dec_price,
            "bid": dec_price,
            "ask": dec_price,
            "change_value": Decimal("0.0"),
            "change_percent": Decimal("0.0"),
            "is_indicative": False,
            "is_stale": False,
            "source_timestamp": source_ts,
            "usd_inr": inr_per_usd,
            "raw": data,
        }

    async def get_authority_rates(self, authority: str = "mcx") -> Optional[Dict[str, Any]]:
        """
        Fetches genuine authority rates from Metals.dev /metal/authority endpoint.
        Supported authorities: 'mcx' or 'ibja'.
        """
        if not settings.METALS_DEV_API_KEY:
            logger.warning("[Metals.dev] API key not configured for authority rates.")
            return None

        params = {
            "api_key": settings.METALS_DEV_API_KEY,
            "authority": authority.lower(),
            "currency": "INR",
        }

        data = await self.fetch_with_retry("/metal/authority", params=params)
        if not data or data.get("status") != "success" or "rates" not in data:
            return None

        # Parse timestamp: e.g. "2026-11-24T01:09:06.051Z"
        raw_ts = data.get("timestamp")
        try:
            if raw_ts:
                source_ts = datetime.fromisoformat(raw_ts.replace("Z", "+00:00")).astimezone(timezone.utc)
            else:
                source_ts = datetime.now(timezone.utc)
        except Exception:
            source_ts = datetime.now(timezone.utc)

        rates = data.get("rates", {})
        return {
            "authority": data.get("authority", authority),
            "currency": data.get("currency", "INR"),
            "unit": data.get("unit", "default"),
            "source_timestamp": source_ts,
            "rates": {k: Decimal(str(v)) for k, v in rates.items() if v is not None},
            "raw": data,
        }
